"""
The running events, as the state keeps them, and their scoreboards.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from empire_core.events.models import ShuttingDownEvents, SpecialEvent, SpecialEventInfoRequest
from empire_core.events.service.base import EventsBaseMixin
from empire_core.events.service.campaign import CampaignMixin
from empire_core.events.service.minigames import ImperialPatronageService, MinigamesMixin, WheelOfFortuneService
from empire_core.events.service.scores import ActiveEventsMixin, EventScoresService
from empire_core.events.service.seasons import DaimyoService, EventAccessMixin, EventSeasonsService
from empire_core.events.service.special_servers import (
    BerimondService,
    ChargeCampService,
    SpecialServersService,
)
from empire_core.events.service.tournament import AnnouncementRewardMixin, GrandTournamentService, RiftRaidService
from empire_core.gamedata.ids.events import Event
from empire_core.services.base import BaseService

if TYPE_CHECKING:
    from empire_core.client.client import EmpireClient


class EventsService(
    EventAccessMixin,
    AnnouncementRewardMixin,
    MinigamesMixin,
    CampaignMixin,
    ActiveEventsMixin,
    EventsBaseMixin,
    BaseService,
):
    """
    The server's active events, your event leagues and the events' scoreboards.

    Reached as client.events.
    """

    def __init__(self, client: EmpireClient) -> None:
        super().__init__(client)
        self.scores = EventScoresService(client)
        self.wheel = WheelOfFortuneService(client)
        self.imperial_patronage = ImperialPatronageService(client)
        self.tournament = GrandTournamentService(client)
        self.rift_raid = RiftRaidService(client)
        self.seasons = EventSeasonsService(client)
        self.daimyo = DaimyoService(client)
        self.special_servers = SpecialServersService(client)
        self.charge_camp = ChargeCampService(client)
        self.berimond = BerimondService(client)

    @property
    def shutting_down(self) -> ShuttingDownEvents | None:
        """The events shutting down, whose buildings stay in your castles, from the last ``sde``; None until one
        arrived."""
        return self.client.state.get_shutting_down_events()

    @property
    def running(self) -> dict[int, SpecialEvent]:
        """The running events by id, in the order they started; a copy."""
        return self.client.state.get_events()

    def is_running(self, event: Event | int) -> bool:
        """Whether an event runs and has not ended."""
        return self.client.state.is_event_active(event)

    def refresh(self, *, timeout: float = 5.0) -> dict[int, SpecialEvent]:
        """
        Ask the server for the running events and return them once its ``sei`` is applied.

        The server's answer updates the events as any ``sei`` does; events it does not
        name keep running until a ``see`` or their time ends them. It asks for the ``sei``
        events only: the trigger events (the Kingdom's League, the global effects) come with
        the login data's ``tei`` and the ``tei`` pushes.

        Raises:
            CommandError: The server refused the request
            EmpireTimeoutError: No ``sei`` within ``timeout``

        Client: ``C2SSpecialEventInfoVO`` (bundle line 37406)
        """
        self.send(SpecialEventInfoRequest(), wait=True, timeout=timeout)
        return self.client.state.get_events()


__all__ = [
    "EventsService",
    "EventScoresService",
    "WheelOfFortuneService",
    "ImperialPatronageService",
    "GrandTournamentService",
    "RiftRaidService",
    "EventSeasonsService",
    "DaimyoService",
    "SpecialServersService",
    "ChargeCampService",
    "BerimondService",
]
