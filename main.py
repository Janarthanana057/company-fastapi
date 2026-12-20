
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from database import Base, engine
from models import Employee, User
from routers.employee import router
from routers import auth, user, upload


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Employee Management API",
    version="1.0.0",
    lifespan=lifespan
)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

app.include_router(router)
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(upload.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Employee API"
    }
