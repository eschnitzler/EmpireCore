"""What an EmpireClient does when its session drops (no real socket)."""

from __future__ import annotations

import json
import logging
import ssl
import threading
from collections.abc import Iterator

import pytest
import websocket

from empire_core.client.client import EmpireClient
from empire_core.enums import Kingdom, MovementFilter
from empire_core.exceptions import ReceiveThreadError
from empire_core.network.connection import Frame
from empire_core.protocol.packet import Packet
from tests.network.test_connection import FakeSocket, make_frame
from tests.service_helpers import SERVER_INFO, request_payload
from tests.state.state_helpers import arrive, gam_payload, gcl_payload, login, wait_for


class ClosingSocket:
    """A connected socket whose next recv() finds the server gone."""

    connected = True

    def recv_data(self):
        raise websocket.WebSocketConnectionClosedException("closed by server")

    def send(self, _data):
        pass

    def close(self):
        self.connected = False


@pytest.fixture
def client() -> Iterator[EmpireClient]:
    client = EmpireClient(username="user", password="pass")
    yield client
    client.close()


def drop(client: EmpireClient) -> None:
    """Run the receive loop of a live session until the server closes it."""
    connection = client.connection
    connection.ws = ClosingSocket()  # type: ignore[assignment]
    connection._running = True
    connection._closing = False
    connection._generation += 1
    connection._recv_loop(connection.ws, connection._generation)  # type: ignore[arg-type]


class TestDisconnectCallbacks:
    def test_fires_once_on_an_unexpected_drop_after_the_client_marks_itself_logged_out(self, client):
        seen: list[bool] = []
        client.is_logged_in = True
        client.on_disconnect(lambda: seen.append(client.is_logged_in))

        drop(client)

        assert seen == [False]

    def test_does_not_fire_on_close(self, client):
        calls: list[str] = []
        client.on_disconnect(lambda: calls.append("fired"))
        client.connection._running = True
        client.connection.ws = ClosingSocket()  # type: ignore[assignment]

        client.close()
        # The receive loop then ends on the closed socket without reporting it.
        client.connection._running = True
        client.connection._recv_loop(ClosingSocket(), client.connection._generation)  # type: ignore[arg-type]

        assert calls == []

    def test_a_removed_callback_no_longer_fires(self, client):
        calls: list[str] = []

        def callback() -> None:
            calls.append("fired")

        client.on_disconnect(callback)
        client.on_disconnect(callback)
        drop(client)
        client.on_disconnect.remove(callback)
        client.on_disconnect.remove(callback)
        drop(client)

        assert calls == ["fired"]

    def test_callbacks_are_the_connections_disconnect_listeners(self, client):
        calls: list[str] = []

        def first() -> None:
            calls.append("first")

        def second() -> None:
            calls.append("second")

        client.connection.add_disconnect_listener(first)
        client.on_disconnect(second)
        client.on_disconnect(first)
        drop(client)
        client.connection.remove_disconnect_listener(second)
        drop(client)

        assert calls == ["first", "second", "first"]


class TestStateAfterADrop:
    """The game client forgets the lost session's data; the next login rebuilds it."""

    def test_the_lost_sessions_data_is_forgotten(self, client):
        login(client.state)
        client.state.update_from_packet("gbd", {"gcl": gcl_payload([(5, "Home")], owner_id=1)})
        client.state.update_from_packet("gam", gam_payload(100))
        assert client.state.movements and client.state.castles

        drop(client)

        assert client.state.local_player is None
        assert client.state.castles == {}
        assert client.state.get_all_movements() == []
        assert client.state.get_packet_times() == {}

    def test_callbacks_survive_and_the_drop_fires_none(self, client):
        fired: list[int] = []
        removed: list[int] = []
        client.state.on_incoming_attack(lambda mov: fired.append(mov.movement_id))
        client.state.on_movement_removed(lambda mid: removed.append(mid))
        login(client.state)
        client.state.update_from_packet("gam", gam_payload(100))
        assert wait_for(lambda: fired == [100])

        drop(client)
        # A re-login's movement list: nothing from before the drop is left to merge into.
        login(client.state)
        client.state.update_from_packet("gam", gam_payload(101))

        assert wait_for(lambda: fired == [100, 101])
        assert removed == []
        assert [m.movement_id for m in client.state.get_all_movements()] == [101]

    def test_close_forgets_the_session_too(self, client):
        login(client.state)
        client.close()
        assert client.state.local_player is None


class RecordingSocket:
    connected = True

    def __init__(self) -> None:
        self.sent: list[str] = []

    def send(self, data: str) -> None:
        self.sent.append(data)

    def close(self) -> None:
        self.connected = False


def new_session(client: EmpireClient) -> RecordingSocket:
    """Stand up a fresh live session, as a (re)connect does, that records what it sends."""
    socket = RecordingSocket()
    connection = client.connection
    connection.ws = socket  # type: ignore[assignment]
    connection._running = True
    connection._closing = False
    connection._generation += 1
    return socket


def arrive_packet(client: EmpireClient, command: str, payload: object, error_code: int = 0) -> None:
    frame = f"%xt%{command}%1%{error_code}%{json.dumps(payload)}%"
    client.connection._route_packet(Packet.from_bytes(frame.encode()))


def sent_commands(socket: RecordingSocket) -> list[str]:
    return [frame.split("%")[3] for frame in socket.sent]


@pytest.mark.parametrize("replace", [False, True])
def test_closing_in_subscriber_discards_the_rest_of_the_batch(client, replace):
    new_session(client)
    conn = client.connection
    frames: list[Frame] = []
    conn.add_frame_listener(frames.append)

    def end_session(packet):
        client.close()
        if replace:
            new_session(client)
            conn.create_waiter("gpi")

    conn.subscribe("gam", end_session)
    batch = make_frame("gam", '{"M":[]}') + make_frame("gpi", '{"PID":7}')
    conn._recv_loop(FakeSocket([batch]), conn.generation)

    assert client.state.local_player is None
    assert [frame.command for frame in frames] == ["gam"]
    assert conn.connected == replace
    if replace:
        assert not conn._waiters["gpi"][0].event.is_set()


def test_closing_in_frame_listener_discards_the_current_packet(client):
    new_session(client)
    conn = client.connection
    conn.add_frame_listener(lambda frame: client.close())
    conn._recv_loop(FakeSocket([make_frame("gpi", '{"PID":7}')]), conn.generation)

    assert client.state.local_player is None


def test_a_read_finishing_after_reconnect_cannot_refresh_the_new_session(client):
    new_session(client)
    conn = client.connection

    class StaleSocket(FakeSocket):
        def recv_data(self):
            client.close()
            new_session(client)
            conn._last_recv_at = 123
            return super().recv_data()

    conn._recv_loop(StaleSocket([make_frame("gpi", '{"PID":7}')]), conn.generation)

    assert conn._last_recv_at == 123
    assert client.state.local_player is None


class TestMovementsAfterLogin:
    """The server pushes gam after the login data; the client asks for it only after an mvf push."""

    def test_the_login_data_asks_for_nothing(self, client):
        socket = new_session(client)
        arrive_packet(client, "gbd", {"gpi": {"PID": 1, "PN": "me"}, "mvf": {}})
        assert socket.sent == []

    def test_an_mvf_push_is_followed_by_a_gam_request(self, client):
        socket = new_session(client)
        arrive_packet(client, "mvf", {})
        assert sent_commands(socket) == ["gam"]
        assert request_payload(socket.sent[0]) == {}

    def test_the_gam_an_mvf_asks_for_does_not_answer_a_waiting_get_movements(self, client):
        socket = new_session(client)
        arrive_packet(client, "mvf", {})
        errors: list[Exception] = []

        def get_movements() -> None:
            try:
                client.movements.get_movements(timeout=2.0)
            except Exception as e:
                errors.append(e)

        caller = threading.Thread(target=get_movements)
        caller.start()
        assert not wait_for(lambda: len(socket.sent) == 2, timeout=0.05)

        arrive_packet(client, "gam", {"M": []})
        assert wait_for(lambda: len(socket.sent) == 2)
        arrive_packet(client, "gam", gam_payload(100))
        caller.join(timeout=2)
        assert errors == []
        assert [m.movement_id for m in client.state.get_all_movements()] == [100]

    def test_the_reply_to_a_filter_change_asks_for_the_movements_once(self, client):
        socket = new_session(client)
        replies: list[object] = []
        caller = threading.Thread(
            target=lambda: replies.append(client.movements.set_map_filter(MovementFilter.MARKET_BARROWS, True))
        )
        caller.start()
        assert wait_for(lambda: len(socket.sent) == 1)
        assert request_payload(socket.sent[0]) == {"FID": 2, "ACT": 1}

        arrive_packet(client, "mvf", {"AFS": [2]})
        caller.join(timeout=2)
        assert len(replies) == 1
        assert sent_commands(socket) == ["mvf", "gam"]

    def test_a_refused_mvf_asks_for_nothing(self, client):
        socket = new_session(client)
        arrive_packet(client, "mvf", {}, error_code=1)
        assert socket.sent == []

    def test_a_reconnect_and_login_list_the_movements_again_from_the_pushed_gam(self, client):
        new_session(client)
        arrive_packet(client, "gbd", {"gpi": {"PID": 1, "PN": "me"}})
        arrive_packet(client, "gam", gam_payload(100))
        drop(client)
        assert client.state.get_all_movements() == []

        socket = new_session(client)
        arrive_packet(client, "gbd", {"gpi": {"PID": 1, "PN": "me"}})
        # The server's own gam push after the login data.
        arrive_packet(client, "gam", gam_payload(100))

        assert socket.sent == []
        assert [m.movement_id for m in client.state.get_all_movements()] == [100]


class TestAttacksAcrossAReconnect:
    def test_an_attack_still_on_its_way_is_announced_once(self, client):
        fired: list[int] = []
        client.state.on_incoming_attack(lambda mov: fired.append(mov.movement_id))
        new_session(client)
        arrive_packet(client, "gbd", {"gpi": {"PID": 1, "PN": "me"}})
        arrive_packet(client, "gam", gam_payload(100))
        assert wait_for(lambda: fired == [100])

        drop(client)
        new_session(client)
        arrive_packet(client, "gbd", {"gpi": {"PID": 1, "PN": "me"}})
        arrive_packet(client, "gam", gam_payload(100))
        arrive_packet(client, "gam", gam_payload(101))

        assert wait_for(lambda: fired == [100, 101])
        assert [m.movement_id for m in client.state.get_all_movements()] == [100, 101]

    def test_a_removed_attack_is_forgotten(self, client):
        fired: list[int] = []
        client.state.on_incoming_attack(lambda mov: fired.append(mov.movement_id))
        login(client.state)
        client.state.update_from_packet("gam", gam_payload(100))
        client.state.update_from_packet("mrm", {"MID": 100})
        client.state.update_from_packet("gam", gam_payload(100))
        assert wait_for(lambda: fired == [100, 100])

    def test_an_arrived_attack_is_forgotten(self, client):
        login(client.state)
        client.state.update_from_packet("gam", gam_payload(100))
        assert 100 in client.state._announcer.announced
        arrive(client.state, 100)
        assert 100 not in client.state._announcer.announced


class TestLateDropReport:
    def test_a_drop_reported_after_a_new_session_started_leaves_it_alone(self, client):
        new_session(client)
        stale = client.connection.generation
        new_session(client)
        client.is_logged_in = True
        login(client.state)

        client._session.dropped(stale)

        assert client.is_logged_in
        assert client.state.local_player is not None

    def test_a_drop_of_the_current_session_resets_it(self, client):
        new_session(client)
        client.is_logged_in = True
        login(client.state)

        client._session.dropped(client.connection.generation)

        assert not client.is_logged_in
        assert client.state.local_player is None


class TestBulkLookupOnTheReceiveThread:
    def test_is_refused(self, client):
        socket = new_session(client)
        client.connection._recv_thread = threading.current_thread()
        with pytest.raises(ReceiveThreadError):
            client.player.get_player_details_bulk([1, 2])
        assert socket.sent == []


class DroppingSocket(ClosingSocket):
    """A live socket whose server goes away while a request is in flight."""

    def __init__(self, client: EmpireClient):
        self.client = client

    def send(self, _data):
        drop(self.client)


class TestADropMidScan:
    """A session lost during a map scan is one warning, not five records across four loggers."""

    def scan(self, client: EmpireClient, scan, caplog) -> tuple:
        client.is_logged_in = True
        client.state.update_from_packet("nfo", SERVER_INFO)
        client.connection.ws = DroppingSocket(client)  # type: ignore[assignment]
        client.connection._running = True
        with caplog.at_level(logging.DEBUG, logger="empire_core"):
            result = scan()
        return result, [r for r in caplog.records if r.levelno >= logging.INFO]

    def test_a_chunk_scan_ends_quietly_with_the_chunks_left(self, client, caplog):
        chunks = [(1, 1), (1, 2), (1, 3)]

        result, records = self.scan(
            client, lambda: client.map.scan_chunks(Kingdom.GREEN, chunks, request_timeout=1.0), caplog
        )

        assert result.failed_chunks == tuple(chunks)
        assert [(r.name, r.levelname) for r in records] == [
            ("empire_core.client.session", "WARNING"),
            ("empire_core.map.scanner", "INFO"),
        ]
        assert "user" in records[0].getMessage()
        assert "3 chunk(s)" in records[1].getMessage() and "(1, 2)" not in records[1].getMessage()

    def test_a_kingdom_scan_ends_quietly_with_the_chunks_left(self, client, caplog):
        result, records = self.scan(client, lambda: client.map.scan_kingdom(Kingdom.GREEN, request_timeout=1.0), caplog)

        assert result.failed_chunks
        assert [(r.name, r.levelname) for r in records] == [
            ("empire_core.client.session", "WARNING"),
            ("empire_core.map.scanner", "INFO"),
        ]


class ResetSocket(ClosingSocket):
    """A live socket whose peer resets the connection under the next read."""

    def __init__(self, error: OSError):
        self.error = error

    def recv_data(self):
        raise self.error


class TestAResetPeer:
    """A reset is a drop like a clean close: one warning naming the cause, no traceback."""

    @pytest.mark.parametrize(
        "error",
        [ConnectionResetError(104, "Connection reset by peer"), BrokenPipeError(32, "Broken pipe"), ssl.SSLEOFError()],
    )
    def test_is_logged_once_as_the_sessions_drop_warning(self, client, caplog, error):
        connection = client.connection
        connection.ws = ResetSocket(error)  # type: ignore[assignment]
        connection._running = True
        connection._generation += 1

        with caplog.at_level(logging.DEBUG, logger="empire_core"):
            connection._recv_loop(connection.ws, connection._generation)  # type: ignore[arg-type]

        assert connection.close_error is error
        records = [r for r in caplog.records if r.levelno >= logging.INFO]
        assert all(r.exc_info is None for r in caplog.records)
        assert [(r.name, r.levelname) for r in records] == [("empire_core.client.session", "WARNING")]
        assert (
            records[0].getMessage() == f"Client user disconnected unexpectedly ({str(error) or type(error).__name__})"
        )


def test_leave_frame_listener_can_close_without_restoring_location(client):
    from tests.state.test_session_location import joined

    new_session(client)
    login(client.state, 1001)
    client.is_logged_in = True
    client.state.update_from_packet("jaa", joined())

    def close_on_leave(frame):
        if frame.command == "laa":
            client.close()

    client.connection.add_frame_listener(close_on_leave)
    client.castle.leave_area()
    assert not client.connection.connected
    assert not client.is_logged_in
    assert client.state.get_joined_area() is None
    assert client.state.get_session_location() is None
