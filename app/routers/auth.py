"""Authentication router."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import create_access_token
from app.schemas.auth import UserSignup, UserSignin, Token, UserProfile
from app.services.auth_service import create_user, authenticate_user, get_user_by_email
from app.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/signup", response_model=Token)
async def signup(
    user_data: UserSignup,
    db: AsyncSession = Depends(get_db)
):
    """
    Sign up a new user with background questionnaire.
    
    - **email**: User's email address
    - **password**: User's password
    - **full_name**: Optional full name
    - **software_background**: Software technologies the user knows (e.g., "Python, JavaScript")
    - **hardware_background**: Hardware experience (e.g., "Arduino, Raspberry Pi")
    - **experience_level**: beginner, intermediate, or advanced
    """
    # Check if user already exists
    existing_user = await get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    new_user = await create_user(db, user_data)
    
    # Create access token
    access_token = create_access_token(data={"sub": str(new_user.id)})
    
    return Token(access_token=access_token)


@router.post("/signin", response_model=Token)
async def signin(
    credentials: UserSignin,
    db: AsyncSession = Depends(get_db)
):
    """
    Sign in an existing user.
    
    - **email**: User's email address
    - **password**: User's password
    """
    user = await authenticate_user(db, credentials.email, credentials.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(access_token=access_token)


@router.get("/me", response_model=UserProfile)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile."""
    return current_user
