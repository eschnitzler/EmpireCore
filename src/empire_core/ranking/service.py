"""
Highscore lists and event leaderboards.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from empire_core.enums import RankingType
from empire_core.services.base import BaseService

from .event_models import (
    GetColossusHighscoreRequest,
    GetColossusHighscoreResponse,
    GetSeasonInfoRequest,
    GetSeasonInfoResponse,
    GetSeasonRanksRequest,
    GetSeasonRanksResponse,
    SeasonHighscoreRank,
)
from .models import (
    GetHighscoreRequest,
    GetHighscoreResponse,
    GetRankingListRequest,
    GetRankingListResponse,
    GetRankingWindowRequest,
    GetRankingWindowResponse,
    HighscoreRow,
    LeaderboardScore,
    LeaderboardSearchResult,
    LeagueTypeId,
    SearchRankingListRequest,
    SearchRankingListResponse,
)

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from empire_core.gamedata import Event


class RankingService(BaseService):
    """
    Highscore lists and event leaderboards.
    """

    def get_highscore(
        self, list_type: RankingType, search_value: str, league_type_id: LeagueTypeId = -1, *, timeout: float = 5.0
    ) -> list[HighscoreRow]:
        """
        Search for a highscore entry (e.g. player rank).

        Args:
            list_type: The highscore list (LT)
            search_value: Name to search for, a rank as text, or "-1" for your own rank
            league_type_id: League type id (LID); -1 for none, the client default
            timeout: Timeout in seconds

        Returns:
            The page's rows, each in its list's layout (see ``HIGHSCORE_ROW_LAYOUTS``)

        Note: 'hgh' is shared with the alliance-search command. Requests for it
        run one at a time, but after one times out its late reply can be taken
        by the next, a search_alliances() call included: the reply's ``LT`` and
        ``LID`` need not be the ones asked for, so no reply is refused on them
        (see ``GetHighscoreRequest``).
        """
        request = GetHighscoreRequest(list_type=list_type, league_type_id=league_type_id, search_value=search_value)
        return list(self.request(request, GetHighscoreResponse, timeout=timeout).rows)

    def get_ranking_list(
        self,
        list_type: RankingType,
        rank: int,
        max_results: int,
        league_type_id: LeagueTypeId,
        sub_division_id: int | None = None,
        event_id: Event | None = None,
        *,
        timeout: float = 5.0,
    ) -> list[LeaderboardScore]:
        """
        Get a page of an event leaderboard, from a rank.

        Only works while the list's event runs: the client sends llsp only
        from event leaderboards, and a live server answered NO_EVENT (145)
        for every list with no event running, the regular highscore lists
        included (use :meth:`get_highscore` for those).

        Args:
            list_type: The event's highscore list (LT), e.g. ``RankingType.GRAND_NOBILITY_PRIZE``
            rank: The first rank on the page
            max_results: Entries per page (M)
            league_type_id: The league (LID): the league of the event whose leaderboard it is, as its
                sei entry names it (``client.events.scores.league_id(event_id)``), or another of its
                leagues 1 to its league count; -1 only for the donation ranking. The client pairs
                ``RankingType.GRAND_NOBILITY_PRIZE`` (53) with event 83
                (``LongtermPointEventGlobalLeaderBoardDialog``, bundle line 100411); the other
                dialogs are given their event
            sub_division_id: The alliance event subdivision (SDI), for an alliance event's subdivision ranking
            event_id: The alliance Grand Tournament or raid event (EID), for those events' rankings
            timeout: Timeout in seconds

        Returns:
            List of entries from that rank

        Raises:
            CommandError: NO_EVENT (145) when the list's event is not running

        Client: ``LeaderBoardDataProvider`` (bundle line 75933), built only by
        ``GlobalLeaderBoardComponent.init`` (bundle line 34989) for event leaderboard dialogs
        """
        request = GetRankingListRequest(
            list_type=list_type,
            league_type_id=league_type_id,
            max_results=max_results,
            rank=rank,
            sub_division_id=sub_division_id,
            event_id=event_id,
        )
        return self.request(request, GetRankingListResponse, timeout=timeout).scores

    def get_own_ranking_page(
        self,
        list_type: RankingType,
        max_results: int,
        league_type_id: LeagueTypeId,
        sub_division_id: int | None = None,
        event_id: Event | None = None,
        *,
        timeout: float = 5.0,
    ) -> list[LeaderboardScore]:
        """
        Get the page of an event leaderboard that holds your own score.

        Args:
            list_type: The event's highscore list (LT)
            max_results: Entries per page (M)
            league_type_id: The league (LID), as for :meth:`get_ranking_list`: the event's league,
                ``client.events.scores.league_id(event_id)``
            sub_division_id: The alliance event subdivision (SDI), as for :meth:`get_ranking_list`
            event_id: The alliance Grand Tournament or raid event (EID), as for :meth:`get_ranking_list`
            timeout: Timeout in seconds

        Returns:
            The entries on your page

        Raises:
            CommandError: a live server refused a Grand Nobility Prize list's own page with
                league -1 (GENERAL_ERROR, 1) and answered it with the event's league

        Client: ``LeaderBoardDataProvider.getCurrentPlayerPage`` (bundle line 75941)
        """
        return self.get_ranking_window(
            list_type,
            score_id="",
            max_results=max_results,
            league_type_id=league_type_id,
            sub_division_id=sub_division_id,
            event_id=event_id,
            timeout=timeout,
        )

    def get_ranking_window(
        self,
        list_type: RankingType,
        score_id: str,
        max_results: int,
        league_type_id: LeagueTypeId | None,
        sub_division_id: int | None = None,
        event_id: Event | None = None,
        *,
        timeout: float = 5.0,
    ) -> list[LeaderboardScore]:
        """
        Get the page of an event leaderboard around a score, e.g. a search hit.

        Args:
            list_type: The event's highscore list (LT)
            score_id: A score id from :meth:`search_leaderboard` (SI); empty for your own page
            max_results: Entries per page (M)
            league_type_id: The league the score is in (LID): the search result's ``league_type_id``,
                or for your own page (empty ``score_id``) the event's league, as for :meth:`get_ranking_list`
            sub_division_id: The alliance event subdivision (SDI), as for :meth:`get_ranking_list`
            event_id: The alliance Grand Tournament or raid event (EID), as for :meth:`get_ranking_list`
            timeout: Timeout in seconds

        Returns:
            The entries on that page

        Client: ``LeaderBoardDataProvider.getCurrentSearchPage`` (bundle line 75943)
        """
        request = GetRankingWindowRequest(
            list_type=list_type,
            league_type_id=league_type_id,
            max_results=max_results,
            score_id=score_id,
            sub_division_id=sub_division_id,
            event_id=event_id,
        )
        return self.request(request, GetRankingWindowResponse, timeout=timeout).scores

    def search_leaderboard(
        self,
        list_type: RankingType,
        search_value: str,
        sub_division_id: int | None = None,
        event_id: Event | None = None,
        *,
        timeout: float = 5.0,
    ) -> list[LeaderboardSearchResult]:
        """
        Search an event leaderboard for a name.

        Page to a hit with :meth:`get_ranking_window`, passing its
        ``league_type_id`` and one of its ``score_ids``; the client pages to
        the first hit, or to your own page when there is none. The search
        itself takes no league: ``C2SSearchLeaderboardScoresEventVO`` sends
        only ``LT`` and ``SV``, and the answer groups the hits by league.

        Args:
            list_type: The event's highscore list (LT)
            search_value: The name to search for (SV); must not be empty
            sub_division_id: The alliance event subdivision (SDI), as for :meth:`get_ranking_list`
            event_id: The alliance Grand Tournament or raid event (EID), as for :meth:`get_ranking_list`
            timeout: Timeout in seconds

        Returns:
            The matching score ids, grouped by league

        Raises:
            ValueError: For an empty search, which the client never sends

        Client: ``LeaderBoardDataProvider.searchLeaderBoard`` (bundle line 75942),
        ``onSearchDataReceived`` (bundle line 75952)
        """
        if not search_value:
            raise ValueError("search_value must not be empty")
        request = SearchRankingListRequest(
            list_type=list_type, search_value=search_value, sub_division_id=sub_division_id, event_id=event_id
        )
        return self.request(request, SearchRankingListResponse, timeout=timeout).results

    def get_colossus_highscore(self, search_value: str = "-1", *, timeout: float = 5.0) -> GetColossusHighscoreResponse:
        """Get colossus donors around a name or rank; -1 selects your own page.

        Points remain donation units: the client multiplies them by .01, or .01093 for coin colossus.
        This command names no event; the server selects the running colossus. Refusals raise CommandError.
        Client: ``C2SColossusGetHighscoreVO`` (bundle 59205), ``parse_CHE`` (139783-139790).
        """
        return self.request(
            GetColossusHighscoreRequest(search_value=search_value), GetColossusHighscoreResponse, timeout=timeout
        )

    def get_season_info(self, *, timeout: float = 5.0) -> GetSeasonInfoResponse:
        """Request the current season's division, medals and passes.

        Client: ``SeasonLeagueServer.requestKLI`` and ``parseKLI`` (bundle 142652-142671).
        """
        return self.request(GetSeasonInfoRequest(), GetSeasonInfoResponse, timeout=timeout)

    def get_season_ranks(self, *, timeout: float = 5.0) -> tuple[SeasonHighscoreRank, ...]:
        """Request your current season and season-event ranks.

        Season board pages use get_highscore with KINGDOMS_LEAGUE_SEASON or KINGDOMS_LEAGUE_SEASON_EVENT.
        Client: ``SeasonLeagueServer.requestKLH`` and ``parseKLH`` (bundle 142672-142682).
        """
        return self.request(GetSeasonRanksRequest(), GetSeasonRanksResponse, timeout=timeout).ranks
