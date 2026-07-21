from fastapi import APIRouter,Depends,HTTPException,status
from jose import jwt,JWTError
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from oauth2 import create_access_token,get_current_use,admin_only,create_refresh_token,SECRET_KEY,ALGORITHM,create_reset_token,create_verification_token
from models import User
from database import get_db
import crud
from datetime import datetime
from schemas import UserCreate,UserResponce,UserLogin,Token,RefreshTokenRequest,ChangePassword,ForgotPassword,ResetPassword,VerifyEmail,RegisterResponse
from auth import hash_password,verify_password
router = APIRouter(
    tags=["login"]
)

@router.post("/register",response_model=RegisterResponse)
def register(
        user: UserCreate,
        db: Session = Depends(get_db)
    ):
    user = crud.create_user(db,user)
    verification_token = create_verification_token(
        {
            "sub" : str(user.id)
        }
    )

    return {
        "message": "Refgistration sucessful. please verifey yor email",
        "verification_token": verification_token
    }
@router.post("/login",response_model= Token)
def user_login(
    user : OAuth2PasswordRequestForm = Depends(),
    db : Session = Depends(get_db)
):
    db_user = crud.authentication_user(
        db,
        user.username,
        user.password
    )
    if not db_user:
        raise HTTPException(
        status_code=401,
        detail="Invalid email or password"
    )
    token = create_access_token(
    {"sub": str(db_user.id)}
    )
    refresh_token,expries_at = create_refresh_token(
        {"sub": str(db_user.id)}
    )
    crud.save_refresh_token(
            db =db,
            user_id=db_user.id,
            token=refresh_token,
            expires_at=expries_at
        )
    return {
    "access_token": token,
    "refresh_token" : refresh_token,
    "token_type": "bearer"
    }

@router.get("/profile",response_model=UserResponce)
def profile(current_user: User = Depends(get_current_use)):
    return current_user

@router.post("/refresh")
def refresh_access_token(
    request : RefreshTokenRequest,
    db: Session= Depends(get_db)
    ):

    try:
        payload = jwt.decode(
            request.refresh_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail= " Invalid refresh token"
        )
    
    refresh = crud.get_refresh_token(
        db,
        request.refresh_token
    )
    if refresh is None:
        raise HTTPException(
        status_code=401,
        detail="Invalid refresh token"
    )

    if refresh.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired"
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token"
    )

    user = crud.get_user_by_id(db,int(user_id))

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail= " Invaliedrefrsh token"
        )
    new_access_token = create_access_token(
        {"sub":str(user.id)}

    )
    return {
        "access_token" : new_access_token,
        "token_type" : "bearer"
    }
    
@router.post("/logout")
def logout(
    request : RefreshTokenRequest,
    db:Session = Depends(get_db)
    ):
    present_out = crud.delete_refresh_token(db,request.refresh_token)

    if present_out is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail= " Invilid Refresh token"
        )
    
    return {
        "message" : "secessfully loged out"
    }

@router.put("/change-password")
def change_password(
    request : ChangePassword,
    current_user: User = Depends(get_current_use),
    db : Session = Depends(get_db)
    ):

    if not verify_password(
        request.old_password,
        current_user.password
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail= " Old password is incorrect"
        )
    
    hashed_password = hash_password(request.new_password)

    current_user.password = hashed_password
    db.commit()
    return {
        "message" : "Password changed successfully"
    }

@router.post("/forgot-password")
def forgot_password(
    request :  ForgotPassword,
    db : Session = Depends(get_db)
    ):
    user = crud.get_user_by_email(db,request.email_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail= " User not found"
        )
    reset_token = create_reset_token(
        {
            "sub" : str(user.id)
        }
    )

    return {
        "message": "Password reset link generated successfully",
        "reset_token": reset_token
    }

@router.post("/reset-password")
def reset_password(
    request: ResetPassword,
    db : Session =Depends(get_db)
    ):
    try:
        payload = jwt.decode(
            request.reset_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalide rest token"
        )

    if payload.get("purpose") !="password_reset":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalide rest token"
        )
    user_id = payload.get("sub")
    user = crud.get_user_by_id(db,int(user_id))

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    hashed_password = hash_password(request.new_password)
    user.password = hashed_password
    db.commit()
    db.refresh(user)
    return {
        "message" : "Password reset successfully"
        }

@router.post("/verify-email")
def verify_email(
    request : VerifyEmail,
    db : Session= Depends(get_db)
    ):
    try :
        payload = jwt.decode(
            request.verification_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail= "invalid verification token"
        )
    
    if payload.get("purpose") != "email_verification":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid verification token"
        )
    user_id = payload.get("sub")
    user = crud.get_user_by_id(db,int(user_id))

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=" User not found"
        )
    if not user.is_verified:
        return {
        "message": "Email already verified"
    }
    
    user.is_verified = True
    db.commit()
    db.refresh(user)
    return {
        "message" :" Email verified successfully"
    }



