from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schemas import SupervisorCreate, SupervisorResponse, SupervisorUpdate
from app.services import SupervisorService

router = APIRouter()


@router.post("", response_model=SupervisorResponse, status_code=201)
async def create_supervisor(
    data: SupervisorCreate,
    session: AsyncSession = Depends(get_session),
) -> SupervisorResponse:
    service = SupervisorService(session)
    supervisor = await service.create(data)
    return SupervisorResponse.model_validate(supervisor)


@router.get("", response_model=list[SupervisorResponse])
async def list_supervisors(
    session: AsyncSession = Depends(get_session),
) -> list[SupervisorResponse]:
    service = SupervisorService(session)
    supervisors = await service.list_all()
    return [SupervisorResponse.model_validate(s) for s in supervisors]


@router.get("/{supervisor_id}", response_model=SupervisorResponse)
async def get_supervisor(
    supervisor_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> SupervisorResponse:
    service = SupervisorService(session)
    supervisor = await service.get(supervisor_id)
    return SupervisorResponse.model_validate(supervisor)


@router.put("/{supervisor_id}", response_model=SupervisorResponse)
async def update_supervisor(
    supervisor_id: UUID,
    data: SupervisorUpdate,
    session: AsyncSession = Depends(get_session),
) -> SupervisorResponse:
    service = SupervisorService(session)
    supervisor = await service.update(supervisor_id, data)
    return SupervisorResponse.model_validate(supervisor)


@router.delete("/{supervisor_id}", status_code=204)
async def delete_supervisor(
    supervisor_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> None:
    service = SupervisorService(session)
    await service.delete(supervisor_id)
