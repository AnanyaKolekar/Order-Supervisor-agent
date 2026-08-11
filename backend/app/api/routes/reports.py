from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schemas import FinalReportResponse
from app.services import RunService

router = APIRouter()


@router.get("/{run_id}/summary", response_model=FinalReportResponse)
async def get_run_summary(
    run_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> FinalReportResponse:
    service = RunService(session)
    report = await service.get_summary(run_id)
    if not report:
        raise HTTPException(status_code=404, detail="Final report not yet available")
    return FinalReportResponse.model_validate(report)
