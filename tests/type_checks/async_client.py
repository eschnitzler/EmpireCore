"""Static checks for the return types of async calls, leases and subscriptions."""

from typing_extensions import assert_type

from empire_core import AsyncAccountPool, AsyncEmpireClient, CastleInfo, EventStream, Kingdom, Movement, ScanResult
from empire_core.map import GetMapAreaRequest, GetMapAreaResponse


async def async_api(pool: AsyncAccountPool, query: GetMapAreaRequest) -> None:
    async with pool.leased() as client:
        assert_type(client, AsyncEmpireClient)
        assert_type(await client.run(lambda c: c.castle.get_all()), list[CastleInfo])
        assert_type(await client.run(lambda c: c.map.scan_around(100, 200, 5, Kingdom.GREEN, timeout=2)), ScanResult)
        assert_type(await client.request(query, GetMapAreaResponse), GetMapAreaResponse)
        assert_type(client.listen(client.state.on_incoming_attack_updated), EventStream[Movement, Movement])
