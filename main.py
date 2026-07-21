from fastapi import FastAPI
from routers.employee import router
from database import Base,engine
from models import Employee, User
from routers import auth,user,upload
from fastapi.staticfiles import StaticFiles
Base.metadata.create_all(bind=engine)
app = FastAPI(
    title= "Employee Management API",
    version="1.0.0"
)
app.mount("/uploads",StaticFiles(directory="uploads"),name="uploads")

app.include_router(router)
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(upload.router)
@app.get("/")
def home():
    return {
        "message" : "Welocme to EmpolyeeApi"
    }