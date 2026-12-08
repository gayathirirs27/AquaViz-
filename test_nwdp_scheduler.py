
import asyncio
from unittest.mock import AsyncMock

from app.services.nwdp_scheduler import NWDPScheduler


async def main():

    scheduler = NWDPScheduler()

    # Avoid making actual NWDP API requests.
    scheduler.refresher.refresh_all_states = AsyncMock(
        return_value={
            "total_states": 36,
            "successful_states": 34,
            "partial_states": 1,
            "failed_states": 1,
            "state_results": [],
        }
    )

    print("\n========== SCHEDULER TEST ==========")

    # Test manual refresh.
    result = await scheduler.run_once()

    print("Total states:", result["total_states"])
    print("Successful states:", result["successful_states"])
    print("Partial states:", result["partial_states"])
    print("Failed states:", result["failed_states"])

    print(
        "Refresher called:",
        scheduler.refresher.refresh_all_states.call_count,
    )

    assert result["total_states"] == 36
    assert scheduler.refresher.refresh_all_states.call_count == 1

    # Test overlapping refresh prevention.
    await scheduler._refresh_lock.acquire()

    try:
        blocked_result = await scheduler.run_once()
        assert blocked_result is None

    finally:
        scheduler._refresh_lock.release()

    print("Overlapping refresh prevented: YES")

    # Verify the configured interval.
    print("Refresh interval:", scheduler.interval, "seconds")
    assert scheduler.interval == 43200

    print("\nALL SCHEDULER TESTS PASSED!")


if __name__ == "__main__":
    asyncio.run(main())