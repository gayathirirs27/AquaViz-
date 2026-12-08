
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.services.nwdp_cache import nwdp_cache


router = APIRouter(
    prefix="/api/v1/nwdp",
    tags=["NWDP"],
)


# Location of the 36 state-wise metadata JSON files.
METADATA_DIR = (
    Path(__file__).resolve().parents[3]
    / "resolved_nwdp_station_metadata"
)


def load_all_metadata():
    """
    Load the state-wise metadata JSON files.
    Metadata is read directly from disk, not from the cache.
    """

    metadata_files = sorted(METADATA_DIR.glob("*.json"))

    if not metadata_files:
        raise HTTPException(
            status_code=500,
            detail="No NWDP metadata files found.",
        )

    all_states = []

    for metadata_file in metadata_files:
        with metadata_file.open("r", encoding="utf-8") as file:
            state_data = json.load(file)

        all_states.append(state_data)

    return all_states


def get_state_metadata(state_name: str):
    """
    Find a state's metadata JSON using its actual state name.
    """

    all_states = load_all_metadata()

    for state_data in all_states:
        if state_data.get("state", "").casefold() == state_name.casefold():
            return state_data

    raise HTTPException(
        status_code=404,
        detail=f"Metadata not found for state: {state_name}",
    )


# --------------------------------------------------
# 1. STATES API
# --------------------------------------------------

@router.get("/states")
async def get_states():
    """
    Return all available states and UTs.
    """

    all_states = load_all_metadata()

    return {
        "source": "NWDP",
        "total_states": len(all_states),
        "states": [
            state_data.get("state")
            for state_data in all_states
        ],
    }


# --------------------------------------------------
# 2. STATION METADATA API
# --------------------------------------------------

@router.get("/stations/{state_name}")
async def get_station_metadata(state_name: str):
    """
    Return station metadata directly from the state's JSON file.
    This endpoint does not use the readings cache.
    """

    state_data = get_state_metadata(state_name)

    stations = []

    for station in state_data.get("stations", []):

        metadata = station.get("metadata") or {}

        stations.append({
            "id": station.get("station_id"),
            "station": station.get("station_name"),
            "state": station.get("state"),
            "district": metadata.get("district"),
            "lat": metadata.get("latitude"),
            "long": metadata.get("longitude"),
            "agency": metadata.get("agency"),
            "tehsil": metadata.get("tehsil"),
            "block": metadata.get("block"),
            "village": metadata.get("village"),
        })

    return {
        "source": "NWDP",
        "state": state_name,
        "total_stations": len(stations),
        "data": stations,
    }


# --------------------------------------------------
# 3. LATEST GROUNDWATER READINGS API
# --------------------------------------------------

@router.get("/readings/{state_name}")
async def get_latest_readings(state_name: str):
    """
    Return only the latest cached groundwater readings.

    Each station record contains exactly:
    id, station, state, district, lat, long, gwl, timestamp.
    """

    readings = await nwdp_cache.get_state(state_name)

    return readings


# --------------------------------------------------
# 4. CACHE STATUS API
# --------------------------------------------------

@router.get("/status")
async def get_nwdp_status():
    """
    Return cache refresh information.
    """

    cache_status = await nwdp_cache.get_cache_status()

    return {
        "source": "NWDP",
        "cache": cache_status,
    }
