import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

INDIA_WRIS_BASE_URL = os.getenv(
    "INDIA_WRIS_BASE_URL",
    "https://indiawris.gov.in",
).rstrip("/")


@dataclass(frozen=True)
class DatasetConfig:
    path: str


DATASETS = {
    "groundwater": DatasetConfig(
        path="/Dataset/Ground Water Level",
    ),
    "rainfall": DatasetConfig(
        path="/Dataset/RainFall",
    ),
    "evapotranspiration": DatasetConfig(
        path="/Dataset/Evapo Transpiration",
    ),
}
