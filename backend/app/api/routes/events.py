from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schemas import EventCreate
from app.services import RunService

router = APIRouter()


@router.post("/{run_id}/events")
async def ingest_event(
    run_id: UUID,
    event: EventCreate,
    session: AsyncSession = Depends(get_session),
) -> dict:
    service = RunService(session)
    return await service.ingest_event(run_id, event)
