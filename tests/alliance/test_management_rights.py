"""The gates CastleAllianceMemberSettingsDialog puts before akm and arm, with the rank tables of items 790.06."""

from __future__ import annotations

import pytest

from empire_core.enums import AllianceRank
from tests.alliance.test_service import GOLDEN_AIN, manager_client, with_rank
from tests.service_helpers import conn, xt_packet

# GOLDEN_AIN: 7001 is the leader, 7002 a diplomat, 7003 a member
KICK = ("akm", lambda alliance, player_id: alliance.membership.kick(player_id))
RERANK = ("arm", lambda alliance, player_id: alliance.membership.set_rank(player_id, AllianceRank.SERGEANT))
CALLS = pytest.mark.parametrize("call", [KICK, RERANK], ids=["kick", "rerank"])


def echoing(command: str, *, own_rank: int, own_id: int = 7001):
    return manager_client({command: xt_packet(command, {"ain": GOLDEN_AIN})}, own_rank=own_rank, own_id=own_id)


@CALLS
@pytest.mark.parametrize(
    ("own_rank", "own_id", "member_id"),
    [
        # a diplomat's rerankRight is HANDLE_GENERAL, which a deputy and up hold
        (AllianceRank.SERGEANT, 7003, 7002),
        # the leader's is NEW_LEADER, which only the leader holds
        (AllianceRank.COLEADER, 7002, 7001),
        # a member's is KICK_MEMBER, which a sergeant and up hold
        (AllianceRank.MEMBER, 7002, 7003),
        # never yourself
        (AllianceRank.LEADER, 7001, 7001),
    ],
)
def test_a_member_your_rank_may_not_change_is_refused_unsent(call, own_rank, own_id, member_id):
    _, send = call
    client = manager_client(own_rank=own_rank, own_id=own_id)

    with pytest.raises(ValueError, match="yourself" if own_id == member_id else "may not change player"):
        send(client.alliance, member_id)

    assert conn(client).requested == []


@pytest.mark.parametrize(("own_rank", "member_id"), [(AllianceRank.SERGEANT, 7003), (AllianceRank.COLEADER, 7002)])
def test_a_member_your_rank_may_change_is_kicked(own_rank, member_id):
    client = echoing("akm", own_rank=own_rank)

    client.alliance.membership.kick(member_id)

    assert conn(client).request_payloads == [("akm", {"PID": member_id})]


@pytest.mark.parametrize(
    ("own_rank", "member_id", "rank", "sent"),
    [
        # getInferiorRanks: the leader gives every rank below its own
        (AllianceRank.LEADER, 7002, AllianceRank.COLEADER, True),
        (AllianceRank.LEADER, 7003, AllianceRank.SERGEANT, True),
        # a deputy holds HANDLE_GENERAL, HANDLE_SEAGANT and KICK_MEMBER, not NEW_LEADER
        (AllianceRank.COLEADER, 7002, AllianceRank.MARSHAL, True),
        (AllianceRank.COLEADER, 7002, AllianceRank.MEMBER, True),
        (AllianceRank.COLEADER, 7002, AllianceRank.COLEADER, False),
        # a general gives a sergeant or a member, nothing above
        (AllianceRank.GENERAL, 7003, AllianceRank.SERGEANT, True),
        (AllianceRank.GENERAL, 7003, AllianceRank.GENERAL, False),
        # no right gives the applicant rank
        (AllianceRank.LEADER, 7003, AllianceRank.APPLICANT, False),
    ],
)
def test_the_new_rank_is_one_your_rank_gives(own_rank, member_id, rank, sent):
    client = echoing("arm", own_rank=own_rank)

    if sent:
        client.alliance.membership.set_rank(member_id, rank)
        assert conn(client).request_payloads == [("arm", {"PID": member_id, "R": int(rank)})]
    else:
        with pytest.raises(ValueError, match="may not give rank"):
            client.alliance.membership.set_rank(member_id, rank)
        assert conn(client).requested == []


@pytest.mark.parametrize(("own_rank", "sent"), [(AllianceRank.LEADER, True), (AllianceRank.COLEADER, False)])
def test_only_the_leader_hands_over_the_leadership(own_rank, sent):
    client = echoing("arm", own_rank=own_rank)

    if sent:
        client.alliance.membership.set_rank(7003, AllianceRank.LEADER)
        assert conn(client).request_payloads == [("arm", {"PID": 7003, "R": 0})]
    else:
        with pytest.raises(ValueError, match="may not give rank"):
            client.alliance.membership.set_rank(7003, AllianceRank.LEADER)
        assert conn(client).requested == []


def test_a_rank_the_member_has_already_is_not_sent():
    client = manager_client()

    assert client.alliance.membership.set_rank(7002, AllianceRank.DIPLOMAT) is None
    assert conn(client).requested == []


def test_an_unreadable_member_rank_may_not_be_changed():
    # mayRerank of NaN finds no rank row and asks for right -1, which no rank holds
    members = [*GOLDEN_AIN["A"]["M"], {"OID": 7004, "N": "Odd", "AR": "x", "AID": 301}]
    client = manager_client()
    client.state.update_from_packet("ain", {"A": {**GOLDEN_AIN["A"], "M": members}})

    with pytest.raises(ValueError, match="may not change player"):
        client.alliance.membership.kick(7004)
    assert conn(client).requested == []


def test_an_unreadable_own_rank_is_the_clients_minus_one():
    # int(-1) of gal's R passes hasRight for every right, but -1 is not the leader
    client = echoing("akm", own_rank=-1)
    client.alliance.membership.kick(7002)
    assert conn(client).request_payloads == [("akm", {"PID": 7002})]

    client = manager_client(own_rank=-1)
    with pytest.raises(ValueError, match="may not give rank"):
        client.alliance.membership.set_rank(7003, AllianceRank.LEADER)
    assert conn(client).requested == []


@CALLS
def test_someone_outside_your_alliance_is_refused_unsent(call):
    client = manager_client()

    with pytest.raises(ValueError, match="not a member"):
        call[1](client.alliance, 9999)
    assert conn(client).requested == []


@CALLS
def test_without_your_alliances_members_nothing_is_sent(call):
    client = manager_client(members=False)

    with pytest.raises(ValueError, match="have not arrived"):
        call[1](client.alliance, 7003)
    assert conn(client).requested == []


def own_rank(client):
    return client.state.get_local_player().alliance.rank


def test_your_own_ain_entry_sets_your_rank_over_the_gal():
    client = manager_client(own_rank=AllianceRank.LEADER)
    client.state.update_from_packet("ain", with_rank(7001, AllianceRank.MEMBER))

    assert own_rank(client) is AllianceRank.MEMBER
    with pytest.raises(ValueError, match="may not change player"):
        client.alliance.membership.kick(7003)
    assert conn(client).requested == []

    client.state.update_from_packet("gal", {"AID": 301, "R": AllianceRank.COLEADER})
    assert own_rank(client) is AllianceRank.COLEADER


@pytest.mark.parametrize("command", ["akm", "arm"])
def test_a_kick_or_rerank_reply_carries_your_new_rank(command):
    client = manager_client(own_rank=AllianceRank.LEADER)

    client.state.update_from_packet(command, {"ain": with_rank(7001, AllianceRank.COLEADER)})

    assert own_rank(client) is AllianceRank.COLEADER


WITHOUT_MEMBERS = {key: value for key, value in GOLDEN_AIN["A"].items() if key != "M"}
WITHOUT_YOU = [member for member in GOLDEN_AIN["A"]["M"] if member["OID"] != 7001]


@pytest.mark.parametrize(
    "ain",
    [{"A": WITHOUT_MEMBERS}, {"A": {**GOLDEN_AIN["A"], "M": WITHOUT_YOU}}, with_rank(7001, "x")],
    ids=["no members", "not among them", "unreadable"],
)
def test_an_ain_without_your_readable_entry_keeps_your_rank(ain):
    client = manager_client(own_rank=AllianceRank.GENERAL)

    client.state.update_from_packet("ain", ain)

    assert own_rank(client) is AllianceRank.GENERAL
