"""Authentication API routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from pharmamind.auth.security import create_access_token, hash_password, verify_password
from pharmamind.database import get_db
from pharmamind.models.users import Organization, User, UserRole

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    organization_name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    role: str


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == request.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    slug = request.organization_name.lower().replace(" ", "-")
    org_result = await db.execute(select(Organization).where(Organization.slug == slug))
    org = org_result.scalar_one_or_none()

    if not org:
        org = Organization(name=request.organization_name, slug=slug)
        db.add(org)
        await db.flush()

    user = User(
        email=request.email,
        hashed_password=hash_password(request.password),
        full_name=request.full_name,
        role=UserRole.ADMIN,
        organization_id=org.id,
    )
    db.add(user)
    await db.flush()

    token = create_access_token({"sub": str(user.id), "org": str(org.id), "role": user.role.value})
    return TokenResponse(
        access_token=token, user_id=str(user.id), email=user.email, role=user.role.value
    )


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == request.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    token = create_access_token(
        {"sub": str(user.id), "org": str(user.organization_id), "role": user.role.value}
    )
    return TokenResponse(
        access_token=token, user_id=str(user.id), email=user.email, role=user.role.value
    )
