from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from database import get_db
from schemas import EmployeeCreate,EmployeeResponse
from models import User
import crud
from oauth2 import admin_only
router = APIRouter(
    tags=["Employee"]
)

@router.get("/employee")
def get_employee():
    return {
        "message": "Employee Router Working"
    }
@router.post("/employee",response_model=EmployeeResponse)
def create_employee(
    employee:EmployeeCreate,
    db:Session = Depends(get_db)
    ):
    return crud.create_employee(db,employee)

@router.get("/employees",response_model=list[EmployeeResponse])
def read_employee(
    sort: str | None = None,
    skip : int = 0,
    limit : int = 10,
    db: Session = Depends(get_db)):
    return crud.get_employees(db,sort,skip,limit)

@router.get("/employee/{employee_id}", response_model=EmployeeResponse)
def read_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = crud.get_employee(db, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee
@router.delete("/employee/{employee_id}")
def delect_employee(
    employee_id : int,
    current_user : User = Depends(admin_only),
    db:Session = Depends(get_db)
    ):
    employee =  crud.delete_employee(db,employee_id)

    if employee is None:
        raise HTTPException(
        status_code=404,
        detail="Employee not found"
    )
    return employee
@router.put("/employee/{employee_id}",response_model=EmployeeResponse)
def update_employee(
    employee_id : int,
    updated_employee : EmployeeCreate,
    db: Session = Depends(get_db)
    ):

    employee = crud.update_employee(db,employee_id,updated_employee)

    if employee is None:
        return {
            "message" : "Employee not found"
    
        }
    return employee

@router.get("/employees/company",response_model=list[EmployeeResponse])
def searchcompany(
    company : str, 
    db: Session = Depends(get_db)
    ):

    employee = crud.getcompany(db,company)

    if not employee:
        raise HTTPException(
            status_code=404,
            detail= " no employee found for this company"
        )
    
    return employee

@router.get("/employees/salary",response_model=list[EmployeeResponse])
def searchsalary(
    salary : float,
    db:Session =Depends(get_db)
    ):
    employee = crud.getsalary(db,salary)
    if not employee:
        raise HTTPException(
           status_code= 404,
           detail= " not found the employee salary"

        )
    return employee

from fastapi import HTTPException

@router.get("/employees/search", response_model=list[EmployeeResponse])
def search_employee(
    company: str | None = None,
    salary: float | None = None,
    name: str | None = None,
    db: Session = Depends(get_db)
):

    employees = crud.search_employee(
        db,
        company,
        salary,
        name
    )

    if not employees:
        raise HTTPException(
            status_code=404,
            detail="No employees found"
        )

    return employees
