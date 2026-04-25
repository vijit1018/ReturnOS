from fastapi import APIRouter, Depends, HTTPException, status

from returnos.api.deps import DbSession, require_roles
from returnos.models.enums import UserRole
from returnos.repositories import get_return, list_returns
from returnos.schemas.returns import (
    ReturnCreate,
    ReturnInspectionUpdate,
    ReturnRead,
    ReturnReviewUpdate,
    ReturnStatusUpdate,
)
from returnos.services import (
    create_return_service,
    inspect_return_service,
    review_return_service,
    update_return_status_service,
)

router = APIRouter()


@router.post("", response_model=ReturnRead, status_code=status.HTTP_201_CREATED)
async def create_return(
    payload: ReturnCreate,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> ReturnRead:
    return_request = await create_return_service(session, payload, actor_id=user.id)
    await session.commit()
    return return_request


@router.get("", response_model=list[ReturnRead])
async def get_returns(
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> list[ReturnRead]:
    _ = user
    return await list_returns(session)


@router.get("/{return_id}", response_model=ReturnRead)
async def get_return_by_id(
    return_id: str,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> ReturnRead:
    _ = user
    return_request = await get_return(session, return_id)
    if return_request is None:
        raise HTTPException(status_code=404, detail="Return request not found")
    return return_request


@router.patch("/{return_id}/review", response_model=ReturnRead)
async def review_return(
    return_id: str,
    payload: ReturnReviewUpdate,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> ReturnRead:
    return_request = await review_return_service(session, return_id, payload, actor_id=user.id)
    await session.commit()
    return return_request


@router.patch("/{return_id}/inspection", response_model=ReturnRead)
async def inspect_return(
    return_id: str,
    payload: ReturnInspectionUpdate,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> ReturnRead:
    return_request = await inspect_return_service(session, return_id, payload, actor_id=user.id)
    await session.commit()
    return return_request


@router.patch("/{return_id}/status", response_model=ReturnRead)
async def update_return_status(
    return_id: str,
    payload: ReturnStatusUpdate,
    session: DbSession,
    user=Depends(require_roles(UserRole.ADMIN, UserRole.REVIEWER)),
) -> ReturnRead:
    return_request = await update_return_status_service(session, return_id, payload, actor_id=user.id)
    await session.commit()
    return return_request
