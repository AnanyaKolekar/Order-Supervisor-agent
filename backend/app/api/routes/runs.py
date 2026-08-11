from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schemas import MessageResponse, RunCreate, RunDetailResponse, RunResponse, RunStatus
from app.services import RunService

router = APIRouter()


@router.post("", response_model=RunResponse, status_code=201)
async def create_run(
    data: RunCreate,
    session: AsyncSession = Depends(get_session),
) -> RunResponse:
    service = RunService(session)
    run = await service.create_run(data)
    return RunResponse.model_validate(run)


@router.get("", response_model=list[RunResponse])
async def list_runs(
    status: RunStatus | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
) -> list[RunResponse]:
    service = RunService(session)
    runs = await service.list_runs(status)
    return [RunResponse.model_validate(r) for r in runs]


@router.get("/{run_id}", response_model=RunDetailResponse)
async def get_run(
    run_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> RunDetailResponse:
    service = RunService(session)
    run = await service.get_run(run_id)
    return RunDetailResponse.model_validate(run)


@router.post("/{run_id}/pause", response_model=RunResponse)
async def pause_run(
    run_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> RunResponse:
    service = RunService(session)
    run = await service.pause_run(run_id)
    return RunResponse.model_validate(run)


@router.post("/{run_id}/resume", response_model=RunResponse)
async def resume_run(
    run_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> RunResponse:
    service = RunService(session)
    run = await service.resume_run(run_id)
    return RunResponse.model_validate(run)


@router.post("/{run_id}/terminate", response_model=RunResponse)
async def terminate_run(
    run_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> RunResponse:
    service = RunService(session)
    run = await service.terminate_run(run_id)
    return RunResponse.model_validate(run)
