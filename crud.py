from sqlalchemy.orm import Session
from datetime import datetime
from models import Employee,User,RefreshToken
from schemas import EmployeeCreate,UserCreate,UserRoleUpdate
from auth import hash_password,verify_password
from fastapi import Depends
def create_employee(db:Session,employee: EmployeeCreate):
    db_employee = Employee(
        name = employee.name,
        company = employee.company,
        salary = employee.salary
    )
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee

def get_employees(
        db: Session,
        sort: str | None = None,
        skip : int = 0,
        limit : int = 10
        ):
    quea = db.query(Employee)

    if sort == "name":
        quea = quea.order_by(Employee.name)
    if sort == "company":
        quea = quea.order_by(Employee.company)
    if sort == "salary":
        quea = quea.order_by(Employee.salary)

    return quea.offset(skip).limit(limit).all()
def get_employee(db:Session,employee_id: int):
    return db.query(Employee).filter(Employee.id == employee_id).first()

def delete_employee(db:Session,employee_id: int):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if employee:
        db.delete(employee)
        db.commit()
    return employee

def update_employee(db:Session,employee_id:int, updated_employee : EmployeeCreate):
    empoyee = db.query(Employee).filter(Employee.id == employee_id).first()

    if empoyee:
        empoyee.name = updated_employee.name
        empoyee.company = updated_employee.company
        empoyee.salary = updated_employee.salary
        empoyee.email = updated_employee.email
        empoyee.age = updated_employee.age

        db.commit()
        db.refresh(empoyee)
    return empoyee

def getcompany(db:Session,company):
    employee = db.query(Employee).filter(Employee.company == company).all()
    return employee

def getsalary(db:Session,salary):
    employee = db.query(Employee).filter(Employee.salary == salary).all()
    return employee

from sqlalchemy.orm import Session
from models import Employee

def search_employee(
    db: Session,
    company: str | None = None,
    salary: float | None = None,
    name: str | None = None
):
    query = db.query(Employee)

    if company:
        query = query.filter(Employee.company == company)

    if salary:
        query = query.filter(Employee.salary == salary)

    if name:
        query = query.filter(Employee.name == name)

    return query.all()

def create_user(db:Session,user: UserCreate):
    hashed_password = hash_password(user.password)

    new_user = User(
        username = user.username,
        email = user.email,
        password = hashed_password,
        role="user"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def get_user_by_email(db:Session,email:str):
    return db.query(User).filter(User.email == email).first()

def authentication_user(db:Session, email:str,password:str):
    user = get_user_by_email(db,email)
    if not user:
        return None
    if not verify_password(password,user.password):
        return None
    
    return user

def get_all_users(db:Session):
    return db.query(User).all()

def get_user_by_id(db: Session, user_id : int):
    return db.query(User).filter(User.id == user_id).first()

def update_user_role(
        db:Session ,
        user_id : int,
        role_data : UserRoleUpdate
     ):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        return None
    
    user.role = role_data.role
    db.commit()
    db.refresh(user)
    return user

def delete_user_by_id(db:Session,user_id:int):
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
    return user

def save_refresh_token(
        db:Session,
        user_id:int,
        token:str,
        expires_at :datetime
        ):
    new_refresh_token = RefreshToken(
        user_id = user_id,
        token = token,
        expires_at = expires_at,
        created_at = datetime.utcnow()
    )
    db.add(new_refresh_token)
    db.commit()
    db.refresh(new_refresh_token)

    return new_refresh_token

def get_refresh_token(db: Session, token: str):
    find_refresh = db.query(RefreshToken).filter(RefreshToken.token == token).first()
    return find_refresh

def delete_refresh_token(db: Session, token:str):
    find_token = db.query(RefreshToken).filter(RefreshToken.token==token).first()

    if find_token:
        db.delete(find_token)
        db.commit()
    return find_token
