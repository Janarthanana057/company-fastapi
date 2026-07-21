from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey,Boolean
from database import Base
from sqlalchemy.orm import relationship
class Employee(Base):
    __tablename__ = "employees"

    id  = Column(Integer , primary_key= True,index=True)
    name = Column(String)
    company = Column(String)
    salary = Column(Float)
    email = Column(String, unique=True, nullable=True)
    age = Column(Integer)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key= True,index=True)
    username = Column(String,unique=True,nullable=False)
    email = Column(String,unique=True,nullable=False)
    password = Column(String,nullable=False)
    is_verified = Column(Boolean,default=False)
    profile_image = Column(String,nullable=True)
    role = Column(String,default="user")
    refresh_tokens = relationship(
        "RefreshToken",
        back_populates="user"
        )

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id = Column(Integer,primary_key=True,index=True)
    user_id = Column(Integer,ForeignKey("users.id"))
    token = Column(String)
    expires_at = Column(DateTime)
    created_at = Column(DateTime)
    user = relationship(
    "User",
    back_populates="refresh_tokens"
    )