"""Tests for the response registry and BaseResponse."""

import subprocess
import sys

import pytest
from pydantic import Field, ValidationError

from empire_core.map.models.areas import GetMapAreaRequest, GetMapAreaResponse
from empire_core.protocol.base import BaseResponse, GGECommand, get_response_model
from empire_core.protocol.models import parse_response


class TestRegistry:
    def test_known_commands_registered(self):
        # Importing the models package must register all command modules,
        # including defense (previously forgotten in __init__).
        for command in ("gam", "gaa", "ain", "acm", "acl", "gdi", "dfc", "sdi", "hgh", "gcl", "dcl"):
            assert get_response_model(command) is not None, f"'{command}' not registered"

    def test_unknown_command_returns_none(self):
        assert get_response_model("nonexistent") is None
        assert parse_response("nonexistent", {}) is None

    def test_duplicate_registration_raises(self):
        class UniqueResponse(BaseResponse):
            command = "test_dup_cmd"

        with pytest.raises(TypeError, match="Duplicate response registration"):

            class ConflictingResponse(BaseResponse):
                command = "test_dup_cmd"

    def test_register_opt_out(self):
        class OptOutResponse(BaseResponse, register=False):
            command = "test_optout_cmd"

        assert get_response_model("test_optout_cmd") is None


class TestRequestFields:
    def test_misspelled_request_key_cannot_silently_select_the_default_kingdom(self):
        data = {"x1": 0, "y1": 0, "x2": 2, "y2": 2, "kingom": 2}
        with pytest.raises(ValidationError, match="kingom"):
            GetMapAreaRequest.model_validate(data)

    def test_wire_keys_and_python_names_build_the_same_request(self):
        wire = {"AX1": 0, "AY1": 0, "AX2": 2, "AY2": 2, "KID": 2}
        named = {"x1": 0, "y1": 0, "x2": 2, "y2": 2, "kingdom": 2}
        assert (
            GetMapAreaRequest.model_validate(wire).to_payload() == GetMapAreaRequest.model_validate(named).to_payload()
        )
        assert GetMapAreaRequest.model_validate(named).to_payload() == wire

    def test_a_declared_request_extension_is_serialized(self):
        class ExtendedAreaRequest(GetMapAreaRequest):
            detail: int = Field(alias="D")

        request = ExtendedAreaRequest.model_validate({"x1": 0, "y1": 0, "x2": 2, "y2": 2, "detail": 3})
        assert request.to_payload()["D"] == 3

    def test_unknown_response_keys_still_round_trip(self):
        response = GetMapAreaResponse.model_validate({"KID": 2, "AI": [], "new": [4]})
        assert response.to_payload()["new"] == [4]


class TestBaseResponse:
    def test_error_code_from_payload(self):
        class SomeResponse(BaseResponse, register=False):
            command = "test_some_cmd"

        response = SomeResponse.model_validate({"E": 21})
        assert response.error_code == 21
        assert response.success is False

        ok = SomeResponse.model_validate({})
        assert ok.error_code == 0
        assert ok.success is True

    def test_error_payload_parses_for_registered_models(self):
        # An error-shaped payload ({"E": code} and nothing else) must not
        # raise ValidationError for any registered response model.
        for command in ("ain", "acl", "gam", "gaa", "dfc", "gdi", "gcl"):
            response = parse_response(command, {"E": 21})
            assert response is not None, f"'{command}' has no model"
            assert response.error_code == 21
            assert response.success is False

    def test_to_payload_uses_aliases(self):
        class AliasedResponse(BaseResponse, register=False):
            command = "test_alias_cmd"
            castle_id: int = Field(validation_alias="CID", default=0)

        response = AliasedResponse(castle_id=5)
        assert response.to_payload()["CID"] == 5


@pytest.mark.parametrize("name", ["ANI", "GFC", "SEM"])
def test_commands_the_client_does_not_have_are_gone(name):
    assert not hasattr(GGECommand, name)


DEFERRED = """
import empire_core
from empire_core.castle.models.castles import GetCastlesResponse
before = GetCastlesResponse.__pydantic_complete__
parsed = GetCastlesResponse.model_validate({"PID": 1, "C": []})
print(before, GetCastlesResponse.__pydantic_complete__, parsed.player_id)
"""


def test_models_build_their_validators_on_first_use():
    # Building every model as its class is created made import empire_core take over a second.
    result = subprocess.run([sys.executable, "-c", DEFERRED], capture_output=True, text=True, check=True)
    assert result.stdout.split() == ["False", "True", "1"]


CONCURRENT_FIRST_USE = """
import sys, threading
sys.setswitchinterval(1e-6)
from empire_core.castle.models.actions import SelectCastleResponse
from empire_core.castle.models.objects import CastleBuildings, ConstructionList

models = (SelectCastleResponse, CastleBuildings, ConstructionList)
errors, barrier = [], threading.Barrier(24)

def hit(i):
    barrier.wait()
    try:
        models[i % 3].model_validate({})
    except AttributeError as exc:
        errors.append(exc)
    except Exception:
        pass

threads = [threading.Thread(target=hit, args=(i,)) for i in range(24)]
for t in threads: t.start()
for t in threads: t.join()
print(len(errors), all(m.__pydantic_complete__ for m in models))
"""


def test_threads_can_first_use_a_model_together():
    # pydantic's deferred build is not thread-safe; without the build lock a thread could find the
    # model half built ("has no attribute '__pydantic_core_schema__'")
    for _ in range(5):
        result = subprocess.run(
            [sys.executable, "-c", CONCURRENT_FIRST_USE], capture_output=True, text=True, check=True
        )
        assert result.stdout.split() == ["0", "True"]
