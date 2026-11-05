from datetime import date
from typing import Annotated

import time
import asyncio

import httpx
from fastapi import APIRouter, HTTPException, Query

from app.config import DATASETS
from app.processing.data_cleaner import clean_groundwater_data
from app.services.india_wris_client import (
    create_india_wris_client,
    fetch_india_wris,
)

from app.processing.station_processor import extract_unique_stations
from app.schemas.station import StationListResponse

from app.configuration.india_locations import INDIA_LOCATIONS

from app.processing.date_window import get_recent_date_window
from app.processing.latest_reading_processor import (
    get_latest_readings_per_station,
)

from app.schemas.groundwater import GroundwaterResponse

router = APIRouter(
    prefix="/api/v1/groundwater",
    tags=["Groundwater"],
)


@router.get("/readings", response_model=GroundwaterResponse)
async def get_groundwater_readings(
    state_name: Annotated[str, Query(min_length=1, max_length=100)],
    district_name: Annotated[str, Query(min_length=1, max_length=100)],
    agency_name: Annotated[str, Query(min_length=1, max_length=100)],
    start_date: date,
    end_date: date,
    page: Annotated[int, Query(ge=0)] = 0,
    size: Annotated[int, Query(ge=1, le=5000)] = 100,
):
    """Fetch groundwater readings directly from India-WRIS."""

    if start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be on or before end_date.",
        )

    params = {
        "stateName": state_name,
        "districtName": district_name,
        "agencyName": agency_name,
        "startdate": start_date.isoformat(),
        "enddate": end_date.isoformat(),
        "download": "false",
        "page": page,
        "size": size,
    }

    try:
        payload = await fetch_india_wris(
            DATASETS["groundwater"].path,
            params,
        )

        records = clean_groundwater_data(payload)

    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="India-WRIS returned an unsuccessful HTTP status.",
        ) from exc

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to India-WRIS.",
        ) from exc

    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=502,
            detail="The India-WRIS response could not be validated.",
        ) from exc

    return {
        "success": True,
        "source": "India-WRIS",
        "dataset": "Ground Water Level",
        "filters": {
            "state": state_name,
            "district": district_name,
            "agency": agency_name,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "page": page,
            "size": size,
        },
        "count": len(records),
        "data": records,
    }

@router.get("/stations", response_model=StationListResponse)
async def get_groundwater_stations(
    state_name: Annotated[str, Query(min_length=1, max_length=100)],
    district_name: Annotated[str, Query(min_length=1, max_length=100)],
    agency_name: Annotated[str, Query(min_length=1, max_length=100)],
    start_date: date,
    end_date: date,
    page: Annotated[int, Query(ge=0)] = 0,
    size: Annotated[int, Query(ge=1, le=5000)] = 100,
):
    if start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="start_date must be on or before end_date.",
        )

    params = {
        "stateName": state_name,
        "districtName": district_name,
        "agencyName": agency_name,
        "startdate": start_date.isoformat(),
        "enddate": end_date.isoformat(),
        "download": "false",
        "page": page,
        "size": size,
    }

    try:
        payload = await fetch_india_wris(
            DATASETS["groundwater"].path,
            params,
        )
        records = clean_groundwater_data(payload)
        stations = extract_unique_stations(records)

    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="India-WRIS returned an unsuccessful HTTP status.",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to India-WRIS.",
        ) from exc
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=502,
            detail="The India-WRIS response could not be validated.",
        ) from exc

    return {
        "success": True,
        "source": "India-WRIS",
        "count": len(stations),
        "filters": {
            "state": state_name,
            "district": district_name,
            "agency": agency_name,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "page": page,
            "size": size,
        },
        "data": stations,
    }

@router.get("/map-data")
async def get_groundwater_map_data(
    state_name: Annotated[str, Query(min_length=1, max_length=100)],
    district_name: Annotated[str, Query(min_length=1, max_length=100)],
    agency_name: Annotated[str, Query(min_length=1, max_length=100)] = "CGWB",
    size: Annotated[int, Query(ge=1, le=1000)] = 1000,
):
    start_date, end_date = get_recent_date_window()

    params = {
        "stateName": state_name,
        "districtName": district_name,
        "agencyName": agency_name,
        "startdate": start_date.isoformat(),
        "enddate": end_date.isoformat(),
        "download": "false",
        "page": 0,
        "size": size,
    }

    try:
        payload = await fetch_india_wris(
            DATASETS["groundwater"].path,
            params,
        )

        records = clean_groundwater_data(payload)
        latest_records = get_latest_readings_per_station(records)

    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="India-WRIS returned an unsuccessful HTTP status.",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to connect to India-WRIS.",
        ) from exc
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=502,
            detail="The India-WRIS response could not be validated.",
        ) from exc

    return {
        "success": True,
        "source": "India-WRIS",
        "dataset": "Ground Water Level",
        "filters": {
            "state": state_name,
            "district": district_name,
            "agency": agency_name,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "lookback_days": (end_date - start_date).days + 1,
            "page_size": size,
        },
        "pagination": {
            "pages_fetched": 1,
            "max_pages": 1,
            "limit_reached": False,
        },
        "count": len(latest_records),
        "data": latest_records,
    }


@router.get("/all")
async def get_all_groundwater_map_data(
    state_name: Annotated[str, Query(min_length=1, max_length=100)],
):
    # Find the districts belonging to the selected state.
    districts = INDIA_LOCATIONS.get(state_name.strip())

    if districts is None:
        raise HTTPException(
            status_code=404,
            detail=f"State or Union Territory '{state_name}' was not found.",
        )

    start_date, end_date = get_recent_date_window(lookback_days=200)
    start_time = time.perf_counter()

    all_records = []
    successful_districts = 0
    failed_districts = []

    # Limit concurrent requests to avoid overloading India-WRIS.
    semaphore = asyncio.Semaphore(3)

    async def fetch_district_data(district_name, client):
        params = {
            "stateName": state_name.strip(),
            "districtName": district_name,
            "agencyName": "CGWB",
            "startdate": start_date.isoformat(),
            "enddate": end_date.isoformat(),
            "download": "false",
            "page": 0,
            "size": 1000,
        }

        async with semaphore:
            try:
                district_start = time.perf_counter()

                payload = await fetch_india_wris(
                    DATASETS["groundwater"].path,
                    params,
                    client=client,
                )

                request_seconds = time.perf_counter() - district_start
                records = clean_groundwater_data(payload)

                print(
                    f"[DISTRICT TIMING] {district_name}: "
                    f"{request_seconds:.2f} seconds"
                )

                return district_name, records, True

            except (
                httpx.HTTPStatusError,
                httpx.RequestError,
                ValueError,
                TypeError,
            ) as exc:
                print(
                    f"[DISTRICT ERROR] {district_name}: "
                    f"{type(exc).__name__}: {exc}"
                )
                return district_name, [], False

    # Reuse one HTTP client for all district requests.
    async with create_india_wris_client() as client:
        results = await asyncio.gather(
            *(
                fetch_district_data(district, client)
                for district in districts
            )
        )

    for district_name, records, succeeded in results:
        if succeeded:
            all_records.extend(records)
            successful_districts += 1
        else:
            failed_districts.append(district_name)

    latest_records = get_latest_readings_per_station(all_records)

    elapsed_seconds = time.perf_counter() - start_time

    print(
        f"[GROUNDWATER PERFORMANCE] "
        f"State: {state_name.strip()} | "
        f"Districts: {len(districts)} | "
        f"Duration: {elapsed_seconds:.2f} seconds"
    )

    return {
        "success": len(failed_districts) == 0,
        "source": "India-WRIS",
        "dataset": "Ground Water Level",
        "filters": {
            "state": state_name.strip(),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "lookback_days": (end_date - start_date).days + 1,
        },
        "count": len(latest_records),
        "data": latest_records,
        "retrieval": {
            "districts_attempted": len(districts),
            "districts_succeeded": successful_districts,
            "districts_failed": len(failed_districts),
            "failed_districts": failed_districts,
        },
    }
