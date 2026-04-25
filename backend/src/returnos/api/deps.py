from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.core.security import decode_token
from returnos.db.session import get_db_session
from returnos.models import User
from returnos.models.enums import UserRole
from returnos.repositories import get_user_by_id

DbSession = Annotated[AsyncSession, Depends(get_db_session)]
security = HTTPBearer(auto_error=False)


async def _resolve_user(
    session: DbSession, credentials: HTTPAuthorizationCredentials | None
) -> User | None:
    if credentials is None:
        return None
    payload = decode_token(credentials.credentials)
    user = await get_user_by_id(session, payload["sub"])
    if user is None:
        return None
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    return user


async def get_current_user(
    session: DbSession, credentials: HTTPAuthorizationCredentials | None = Depends(security)
) -> User:
    user = await _resolve_user(session, credentials)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return user


async def get_optional_current_user(
    session: DbSession, credentials: HTTPAuthorizationCredentials | None = Depends(security)
) -> User | None:
    return await _resolve_user(session, credentials)


def require_roles(*roles: UserRole):
    async def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            allowed_roles = ", ".join(role.value for role in roles)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {allowed_roles}",
            )
        return user

    return dependency
