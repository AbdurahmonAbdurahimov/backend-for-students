from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.services.auth_service import AuthService
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.schemas.common import success_response
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    summary="Register a new user",
    description="Create a new user account. Returns the created user profile.",
    status_code=201,
)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    user = service.register(data)
    return success_response("Registration successful", user.model_dump())


@router.post(
    "/login",
    summary="Login",
    description="Authenticate with email and password. Returns a JWT Bearer token.",
    response_model=TokenResponse,
)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.login(data)


@router.get(
    "/me",
    summary="Get current user",
    description="Returns the authenticated user's profile. Requires Bearer token.",
)
def me(current_user: User = Depends(get_current_user)):
    return success_response(
        "Current user retrieved",
        UserResponse.model_validate(current_user).model_dump(),
    )
