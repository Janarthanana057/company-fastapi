from fastapi import Depends,APIRouter,HTTPException,status
from sqlalchemy.orm import Session
from schemas import UserResponce,UserRoleUpdate,UserUpdate
from database import get_db
from oauth2 import admin_only,get_current_use
from models import User
import crud

router = APIRouter(
    tags=["Users"]
)

@router.get("/users",response_model=list[UserResponce])
def get_all_users(
    current_user : User= Depends(admin_only),
    db : Session = Depends(get_db)
    ):
    return crud.get_all_users(db)

@router.get("/user/{user_id}",response_model=UserResponce)
def get_user(
    user_id :int,
    current_user : User =Depends(admin_only),
    db :Session = Depends(get_db)
    ):
    user = crud.get_user_by_id(db,user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.post("/user/{user_id}/role",response_model=UserResponce)
def upate_use_role(
    user_id : int,
    role_data : UserRoleUpdate,
    current_user : User = Depends(admin_only),
    db : Session = Depends(get_db)
    ):
    user = crud.update_user_role(db,user_id,role_data)

    if user is None:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail= "User not found"
        )
    
    return user

@router.delete("/user/{user_id}",response_model=UserResponce)
def delete_user(
    user_id:int,
    current_user : User = Depends(admin_only),
    db: Session = Depends(get_db)
    ):
    user = crud.delete_user_by_id(db,user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found"
        )
    return user
    
@router.get("/me",response_model=UserResponce)
def get_me(
    current_user: User = Depends(get_current_use)
    ):
    return current_user

@router.put("/user",response_model=UserResponce)
def user_update(
    user : UserUpdate,
    current_user : User = Depends(get_current_use),
    db: Session= Depends(get_db)
    ):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user and existing_user.id != current_user.id:
        raise HTTPException(
        status_code=400,
        detail="Email already exists"
    )
    if user.username is not None:
        current_user.username = user.username
    if user.email is  not None:    
        current_user.email = user.email
    db.commit()
    db.refresh(current_user)

    return current_user

@router.get("/userss", response_model=list[UserResponce])
def get_users(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_use)
):
    if current_user.role != "admin":
        raise HTTPException(
        status_code=403,
        detail="Not authorized"
    )
    skip = (page - 1) * limit

    users = db.query(User).offset(skip).limit(limit).all()

    return users

@router.get("/search",response_model=UserResponce)
def search(
    username : str,
    current_user : User = Depends(get_current_use),
    db: Session = Depends(get_db)
    ):

    user = db.query(User).filter(User.username==username).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Username not found"
        )
    return user

@router.get("/searchall",response_model=list[UserResponce])
def search_all(
    page : int = 1 ,
    limit : int = 10,
    search : str | None = None,
    role : str | None = None,
    sort: str | None = None,
    current_user: User = Depends(get_current_use),
    db: Session = Depends(get_db)
    ):
    skip = (page - 1) * limit
    query = db.query(User)
    if search:
        query = db.query(User).filter(User.username.ilike(f"%{search}%"))
    if role:
        query = db.query(User).filter(User.role == role)

    if sort == "username":
        query = query.order_by(User.username.asc())

    elif sort == "-username":
        query = query.order_by(User.username.desc())

    elif sort == "email":
        query = query.order_by(User.email.asc())

    elif sort == "-email":
        query = query.order_by(User.email.desc())
    
    users = query.offset(skip).limit(limit).all()
    return users