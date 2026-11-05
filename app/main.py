
from fastapi import FastAPI

from app.api.routes.groundwater import router as groundwater_router

app = FastAPI(
    title="AquaViz API",
    description="On-demand groundwater monitoring and resource evaluation",
    version="1.0.0",
)


@app.get("/")
async def root():
    return {
        "application": "AquaViz",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


app.include_router(groundwater_router)
