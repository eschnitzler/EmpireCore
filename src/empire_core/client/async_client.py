"""Run the threaded client from asyncio, keeping its requests off the event loop."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Iterable
from contextvars import copy_context
from types import TracebackType
from typing import Any, TypeVar, overload

from pydantic import SecretStr
from typing_extensions import Unpack

from empire_core.client.client import EmpireClient
from empire_core.client.stream import Args, EventStream
from empire_core.config import EmpireConfig
from empire_core.protocol.base import BaseRequest, BaseResponse
from empire_core.state.manager import GameState

T = TypeVar("T")
R = TypeVar("R", bound=BaseResponse)


def _submit(operation: Callable[[], T]) -> asyncio.Future[T]:
    # Like to_thread, but retain the executor future itself. Even cancellation
    # of every Task at loop shutdown must not hide a still-running pool login.
    return asyncio.get_running_loop().run_in_executor(None, copy_context().run, operation)


async def _finish(worker: asyncio.Future[T]) -> T:
    """Deliver cancellation only after the thread is done using the client."""
    cancelled = None
    while not worker.done():
        try:
            # wait never cancels its inputs, even on a second cancellation.
            await asyncio.wait((worker,))
        except asyncio.CancelledError as exc:
            cancelled = exc
    if cancelled is not None:
        # Keep a simultaneous worker error available as the cause.
        raise cancelled from (None if worker.cancelled() else worker.exception())
    return worker.result()


class AsyncEmpireClient:
    """An asyncio facade for one :class:`EmpireClient`.

    Use on one event loop. Entering an async context leaves login explicit,
    and exiting closes the session even on error. Use :meth:`run` for any
    synchronous service call and :meth:`listen` directly for events::

        async with AsyncEmpireClient() as client:
            await client.login()
            castles = await client.run(lambda c: c.castle.get_all())

    Pass an existing client with ``client=`` instead of login settings to
    use its services, session and state. Context exit closes that client too.
    """

    def __init__(
        self,
        username: str | None = None,
        password: str | SecretStr | None = None,
        config: EmpireConfig | None = None,
        login_token: str | None = None,
        keep_session: bool = False,
        special_server_token: str | None = None,
        *,
        client: EmpireClient | None = None,
    ):
        if client is not None:
            settings = (username, password, config, login_token, special_server_token)
            if keep_session or any(value is not None for value in settings):
                raise ValueError("Supply either an existing client or login settings")
            self._client = client
        else:
            self._client = EmpireClient(username, password, config, login_token, keep_session, special_server_token)
        self._expired = False
        self._pending: set[asyncio.Future[Any]] = set()

    def _active(self) -> EmpireClient:
        if self._expired:
            raise RuntimeError("This account lease has ended")
        return self._client

    @property
    def username(self) -> str | None:
        """The account name, if set."""
        return self._active().username

    @property
    def is_logged_in(self) -> bool:
        """Whether the session is logged in."""
        return self._active().is_logged_in

    @property
    def state(self) -> GameState:
        """The same live state as the threaded client."""
        return self._active().state

    async def run(self, operation: Callable[[EmpireClient], T]) -> T:
        """Run a synchronous function with the client on a worker thread.

        Returns the function's result or propagates its exception. Cancellation
        waits for the function to finish, so its client cannot return to the pool
        mid-request. Set timeouts on the service calls themselves.
        """
        client = self._active()
        worker = _submit(lambda: operation(client))
        self._pending.add(worker)
        try:
            return await _finish(worker)
        finally:
            self._pending.remove(worker)

    async def login(self, recaptcha_token: str | Callable[[], str] | None = None, *, retry: bool = False) -> None:
        """Log in off the event loop, with the same retry rules as EmpireClient."""
        await self.run(lambda c: c.login(recaptcha_token, retry=retry))

    async def send(
        self, request: BaseRequest, wait: bool = False, timeout: float = 5.0, *, spend_rubies: bool = False
    ) -> BaseResponse | None:
        """Send a request, optionally waiting for a reply."""
        return await self.run(lambda c: c.send(request, wait=wait, timeout=timeout, spend_rubies=spend_rubies))

    async def request(
        self, request: BaseRequest, response_type: type[R], timeout: float = 5.0, *, spend_rubies: bool = False
    ) -> R:
        """Send a request and require its typed reply."""
        return await self.run(lambda c: c.request(request, response_type, timeout=timeout, spend_rubies=spend_rubies))

    @overload
    def listen(
        self, source: Callable[[Callable[[Unpack[Args]], Any]], object], /, *, maxsize: int = 0
    ) -> EventStream[Unpack[Args]]: ...

    @overload
    def listen(
        self, *sources: Callable[[Callable[..., Any]], object], names: Iterable[str] | None = None, maxsize: int = 0
    ) -> EventStream[Unpack[tuple[Any, ...]]]: ...

    def listen(
        self, *sources: Callable[..., object], names: Iterable[str] | None = None, maxsize: int = 0
    ) -> EventStream[Unpack[tuple[Any, ...]]]:
        """Create an event stream on this loop. Use it directly in ``async with``."""
        return self._active().listen(*sources, names=names, maxsize=maxsize)

    def close_streams(self) -> None:
        """End every open event stream."""
        self._active().close_streams()

    async def _drain(self) -> None:
        if self._pending:
            await _finish(asyncio.gather(*self._pending, return_exceptions=True))

    async def _expire(self) -> None:
        # Other tasks can still hold this facade after leaving pool.leased().
        self._expired = True
        await self._drain()

    async def close(self) -> None:
        """Finish outstanding work and disconnect. Streams survive as on EmpireClient."""
        try:
            await self._drain()
        finally:
            await self.run(lambda c: c.close())

    async def __aenter__(self) -> AsyncEmpireClient:
        self._active()
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc_value: BaseException | None, traceback: TracebackType | None
    ) -> None:
        await self.close()
