from fastapi import APIRouter,UploadFile,File ,HTTPException,status,Depends
from oauth2 import get_current_use
import uuid
from models import User
from sqlalchemy.orm import Session
from database import get_db
import os
allowed_type = ["image/jpeg","image/png"]
MAX_FILE_SIZE = 1 * 1024 * 1024   # 5 MB

router = APIRouter(
    tags=["Documents"]
)

@router.post("/upload")
async def upload_file(
    file :UploadFile = File(...),
    current_user: User = Depends(get_current_use),
    db : Session = Depends(get_db)
    ):
    
    if file.content_type not in allowed_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=" Only JPG and PNG files are allowed"
        )
    unique_id = uuid.uuid4()
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size should not exceed 5 MB"
        )
    
    if current_user.profile_image:
        if os.path.exists(current_user.profile_image):
            os.remove(current_user.profile_image)
        
    new_filename = str(unique_id) + "_" + file.filename
    with open(f"uploads/{new_filename}","wb") as f:
        f.write(contents)


    current_user.profile_image = f"uploads/{new_filename}"
    db.commit()
    db.refresh(current_user)
    
    return {
        "message": "File uploaded successfully",
        "path": current_user.profile_image
        }