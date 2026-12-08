
import json
from typing import Any

import httpx


NWDP_API_URL = (
    "https://nwdp.nwic.gov.in/api/3/action/datastore_search"
)


def create_nwdp_client() -> httpx.AsyncClient:
    """Create an asynchronous HTTPX client for NWDP."""

    return httpx.AsyncClient(
        timeout=httpx.Timeout(30.0),
        follow_redirects=True,
        headers={
            "Accept": "application/json"
        }
    )


async def fetch_latest_nwdp_reading(
    client: httpx.AsyncClient,
    resource_id: str,
    station_name: str,
) -> dict[str, Any] | None:
    """
    Fetch the latest available groundwater reading
    for one station from a specific NWDP resource.
    """

    params = {
        "resource_id": resource_id,
        "filters": json.dumps({
            "Station": station_name
        }),
        "sort": "_id desc",
        "limit": 1,
    }

    response = await client.get(
        NWDP_API_URL,
        params=params,
    )

    response.raise_for_status()

    payload = response.json()

    if not isinstance(payload, dict):
        raise ValueError("Expected an NWDP JSON object.")

    if not payload.get("success"):
        raise ValueError("NWDP API returned success=False.")

    records = payload.get("result", {}).get("records", [])

    if not isinstance(records, list):
        raise ValueError("Invalid records format in NWDP response.")

    if not records:
        return None

    record = records[0]

    if not isinstance(record, dict):
        raise ValueError("Invalid NWDP record format.")

    returned_station = record.get("Station", "")

    if (
        not isinstance(returned_station, str)
        or returned_station.strip().casefold()
        != station_name.strip().casefold()
    ):
        raise ValueError(
            f"Station mismatch: requested '{station_name}', "
            f"received '{returned_station}'."
        )

    return record
