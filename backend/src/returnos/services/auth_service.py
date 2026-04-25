from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.core.security import create_access_token, hash_password, verify_password
from returnos.models import User
from returnos.models.enums import UserRole
from returnos.repositories import count_users_by_role, create_user, get_user_by_email
from returnos.schemas.auth import UserCreate
from returnos.services.audit_service import record_audit_event


async def register_user(
    session: AsyncSession, payload: UserCreate, actor: User | None = None
) -> User:
    existing = await get_user_by_email(session, payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    admin_count = await count_users_by_role(session, UserRole.ADMIN)
    if payload.role == UserRole.ADMIN and admin_count > 0:
        if actor is None or actor.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can create additional admin accounts",
            )

    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
    )
    user = await create_user(session, user)
    await record_audit_event(
        session,
        actor_id=user.id,
        entity_type="user",
        entity_id=user.id,
        action="registered",
        metadata={"email": user.email, "role": user.role.value},
    )
    return user


async def login_user(session: AsyncSession, email: str, password: str) -> tuple[str, User]:
    user = await get_user_by_email(session, email)
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(user.id)
    return token, user
