from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes import events, instructions, reports, runs, supervisors
from app.core.exceptions import AppError
from app.core.logging import setup_logging
from app.database.session import get_session
from app.schemas import DashboardMetrics

setup_logging()

app = FastAPI(
    title="Order Supervisor AI",
    description="AI-powered order supervision platform with Temporal workflows",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.get("/health")
async def health() -> dict:
    return {"status": "healthy"}


@app.get("/api/metrics", response_model=DashboardMetrics)
async def get_metrics(session: AsyncSession = Depends(get_session)) -> DashboardMetrics:
    from app.services import RunService

    service = RunService(session)
    metrics = await service.get_metrics()
    return DashboardMetrics(**metrics)


app.include_router(supervisors.router, prefix="/api/supervisors", tags=["Supervisors"])
app.include_router(runs.router, prefix="/api/runs", tags=["Runs"])
app.include_router(events.router, prefix="/api/runs", tags=["Events"])
app.include_router(instructions.router, prefix="/api/runs", tags=["Instructions"])
app.include_router(reports.router, prefix="/api/runs", tags=["Reports"])
