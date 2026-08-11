from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.schemas import InstructionCreate, InstructionResponse
from app.services import RunService

router = APIRouter()


@router.post("/{run_id}/instructions", response_model=InstructionResponse, status_code=201)
async def inject_instruction(
    run_id: UUID,
    data: InstructionCreate,
    session: AsyncSession = Depends(get_session),
) -> InstructionResponse:
    service = RunService(session)
    instruction = await service.inject_instruction(run_id, data)
    return InstructionResponse.model_validate(instruction)
