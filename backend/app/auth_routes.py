from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .audit import record_audit_event
from .auth import get_current_user
from .auth_schemas import LoginRequest, TokenResponse, UserResponse
from .database import get_db
from .models import UserAccount
from .security import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/token", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(UserAccount).where(UserAccount.username == payload.username))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        record_audit_event(
            db, actor_user_id=user.id if user else None,
            event_type="auth.login", resource_type="user",
            resource_id=str(user.id) if user else None, outcome="denied",
            details={"reason": "invalid_credentials", "client": request.client.host if request.client else None},
        )
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    record_audit_event(
        db, actor_user_id=user.id, event_type="auth.login",
        resource_type="user", resource_id=str(user.id), outcome="success",
        details={"client": request.client.host if request.client else None},
    )
    db.commit()
    return TokenResponse(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserResponse)
def me(user: UserAccount = Depends(get_current_user)) -> UserResponse:
    return UserResponse(id=user.id, username=user.username, email=user.email, is_active=user.is_active)
