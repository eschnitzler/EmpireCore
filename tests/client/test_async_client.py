"""Async facade against the real services and pool, without a server."""

import asyncio
import threading
from contextvars import ContextVar

import pytest
from pydantic import SecretStr

from empire_core import (
    Account,
    AsyncAccountPool,
    AsyncEmpireClient,
    EmpireClient,
    Kingdom,
    PoolExhaustedError,
    ScanResult,
)
from empire_core.accounts import AccountRegistry
from empire_core.config import default_config
from empire_core.map import GetMapAreaRequest, GetMapAreaResponse
from tests.client.test_disconnect import drop


@pytest.fixture
def registry(monkeypatch):
    registry = AccountRegistry()
    account = Account(username="scanner", password=SecretStr("test"), world=default_config.default_zone, tags=["map"])
    monkeypatch.setattr(registry, "get_all", lambda: [account])
    return registry


def test_login_scan_and_close_run_on_workers_and_listen_on_the_calling_loop(monkeypatch):
    caller = threading.get_ident()
    token = ContextVar[str]("token")
    calls = []
    original_close = EmpireClient.close

    def login(client, recaptcha_token, *, retry):
        assert threading.get_ident() != caller
        assert (client.username, recaptcha_token, retry) == ("scanner", "captcha", True)
        calls.append("login")

    def request(client, request, response_type, *, timeout, spend_rubies):
        assert threading.get_ident() != caller
        assert token.get() == "test"
        assert isinstance(request, GetMapAreaRequest)
        assert (request.x1, request.y1, timeout, spend_rubies) == (95, 195, 2, False)
        assert response_type is GetMapAreaResponse
        calls.append("scan")
        return GetMapAreaResponse()

    def close(client):
        assert threading.get_ident() != caller
        calls.append("close")
        original_close(client)

    monkeypatch.setattr(EmpireClient, "login", login)
    monkeypatch.setattr(EmpireClient, "request", request)
    monkeypatch.setattr(EmpireClient, "close", close)

    async def scenario():
        token.set("test")
        async with AsyncEmpireClient(username="scanner") as client:
            assert not calls
            await client.login("captcha", retry=True)
            async with client.listen(names={"disconnect"}) as events:
                result = await client.run(lambda c: c.map.scan_around(100, 200, 5, Kingdom.GREEN, timeout=2))
                assert result == ScanResult([], {}, Kingdom.GREEN)
                await client.run(drop)
                assert (await asyncio.wait_for(anext(events), 2)).name == "disconnect"

    asyncio.run(scenario())
    assert calls == ["login", "scan", "close"]


def test_protocol_forwarding_and_worker_error(monkeypatch):
    query = GetMapAreaRequest(kingdom=Kingdom.GREEN, x1=1, y1=1, x2=2, y2=2)
    response = GetMapAreaResponse()

    def send(client, request, wait, timeout, *, spend_rubies):
        assert (request, wait, timeout, spend_rubies) == (query, True, 3, True)
        return response

    monkeypatch.setattr(EmpireClient, "send", send)

    async def scenario():
        async with AsyncEmpireClient() as client:
            assert await client.send(query, wait=True, timeout=3, spend_rubies=True) is response
            assert await client.request(query, GetMapAreaResponse, timeout=3, spend_rubies=True) is response
            with pytest.raises(ZeroDivisionError):
                await client.run(lambda c: 1 / 0)

    asyncio.run(scenario())


def test_leased_releases_on_error_and_expires_even_when_kept(monkeypatch, registry):
    logged_in = []

    def login(client):
        client.is_logged_in = True
        monkeypatch.setattr(type(client.connection), "connected", property(lambda self: True))
        logged_in.append(client)

    monkeypatch.setattr(EmpireClient, "login", login)

    async def scenario():
        async with AsyncAccountPool(registry, keep_alive=True) as pool:
            with pytest.raises(ValueError, match="caller"):
                async with pool.leased(tag="MAP") as first:
                    assert first.username == "scanner"
                    with pytest.raises(PoolExhaustedError):
                        async with pool.leased(username="scanner"):
                            pytest.fail("already busy")
                    raise ValueError("caller")
            async with pool.leased(username="scanner") as second:
                assert second.state is logged_in[0].state
                with pytest.raises(RuntimeError, match="lease"):
                    await first.run(lambda c: c.username)
                with pytest.raises(RuntimeError, match="lease"):
                    first.listen()
        assert len(logged_in) == 1
        assert not logged_in[0].is_logged_in

    asyncio.run(scenario())


@pytest.mark.parametrize("stage", ["login", "request", "close"])
def test_repeated_cancellation_waits_for_worker_before_releasing(stage, monkeypatch, registry):
    started = threading.Event()
    resume = threading.Event()
    closed = []
    original_close = EmpireClient.close

    def pause():
        started.set()
        assert resume.wait(5)

    def login(client):
        if stage == "login":
            pause()

    def close(client):
        if stage == "close":
            pause()
        original_close(client)
        closed.append(client.username)

    monkeypatch.setattr(EmpireClient, "login", login)
    monkeypatch.setattr(EmpireClient, "close", close)

    async def scenario():
        async with AsyncAccountPool(registry) as pool:

            async def borrow():
                async with pool.leased() as client:
                    assert stage != "login"
                    if stage == "request":
                        await client.run(lambda c: pause())

            task = asyncio.create_task(borrow())
            try:
                assert await asyncio.to_thread(started.wait, 3)
                for _ in range(2):
                    task.cancel()
                    await asyncio.sleep(0)
                assert not task.done()
                assert not closed
                with pytest.raises(PoolExhaustedError):
                    async with pool.leased(login=False):
                        pytest.fail("worker still owns the account")
            finally:
                resume.set()
            with pytest.raises(asyncio.CancelledError):
                await task
            assert closed == ["scanner"]
            async with pool.leased(login=False):
                pass

    asyncio.run(scenario())


def test_lease_waits_for_work_started_in_another_task(registry):
    resume = threading.Event()

    async def scenario():
        pool = AsyncAccountPool(registry)
        started = threading.Event()
        exiting = asyncio.Event()
        loop = asyncio.get_running_loop()

        def background(client):
            started.set()
            assert resume.wait(5)
            return client.username

        async def borrow():
            async with pool.leased(login=False) as client:
                job = loop.create_task(client.run(background))
                assert await asyncio.to_thread(started.wait, 3)
                exiting.set()
            return job

        task = asyncio.create_task(borrow())
        try:
            await asyncio.wait_for(exiting.wait(), 4)
            with pytest.raises(PoolExhaustedError):
                async with pool.leased(login=False):
                    pytest.fail("worker still owns the account")
            await pool.close()
            with pytest.raises(RuntimeError, match="closed"):
                async with pool.leased(login=False):
                    pytest.fail("no new leases")
        finally:
            resume.set()
        assert await (await task) == "scanner"

    asyncio.run(scenario())


def test_existing_client_and_login_failure(monkeypatch):
    sync = EmpireClient(username="scanner")
    with pytest.raises(ValueError):
        AsyncEmpireClient(username="other", client=sync)
    closed = []
    original_close = EmpireClient.close

    def login(*args, **kwargs):
        raise ValueError("login failed")

    def close(client):
        original_close(client)
        closed.append(client)

    monkeypatch.setattr(EmpireClient, "login", login)
    monkeypatch.setattr(EmpireClient, "close", close)

    async def scenario():
        with pytest.raises(ValueError, match="login failed"):
            async with AsyncEmpireClient(client=sync) as client:
                assert not client.is_logged_in
                async with client.listen(client.state.on_incoming_attack_updated) as events:
                    client.close_streams()
                    with pytest.raises(StopAsyncIteration):
                        await asyncio.wait_for(anext(events), 2)
                await client.login()

    asyncio.run(scenario())
    assert closed == [sync]
