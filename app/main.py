
from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.api.routes.nwdp import router as nwdp_router
from app.api.routes.forecast import router as forecast_router
from app.services.xgboost_model_service import load_xgboost_model
from app.services.nwdp_scheduler import nwdp_scheduler
from app.api.routes.crop_recommendation import router as crop_recommendation_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage AquaViz application startup and shutdown.
    """

    # STARTUP
    print("Starting AquaViz backend...")

    # Load the 30-day XGBoost model once.
    load_xgboost_model()

    print("XGBoost model initialized.")

    # Start NWDP background scheduler.
    # Initial country-wide refresh runs automatically.
    nwdp_scheduler.start()

    print("NWDP scheduler started.")

    yield

    # SHUTDOWN
    print("Shutting down AquaViz backend...")

    await nwdp_scheduler.stop()

    print("NWDP scheduler stopped.")


app = FastAPI(
    title="AquaViz API",
    description="Groundwater Monitoring and Resource Evaluation",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {
        "application": "AquaViz",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
    }


# NWDP endpoints
app.include_router(nwdp_router)
# Groundwater forecast endpoints
app.include_router(forecast_router)
# Crop guidance endpoints
app.include_router(crop_recommendation_router)