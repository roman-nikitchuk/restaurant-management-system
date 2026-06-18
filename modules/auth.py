import hashlib
from collections import namedtuple
from database.connection import get_session
from database.models import Employee

EmployeeInfo = namedtuple("EmployeeInfo", ["id", "name", "role_name"])


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def login(login_name: str, password: str):
    session = get_session()
    try:
        emp = (
            session.query(Employee)
            .filter(Employee.login == login_name)
            .first()
        )
        if not emp or not emp.password:
            return None
        if emp.password != hash_password(password):
            return None
        role_name = emp.role.name.lower() if emp.role else ""
        return EmployeeInfo(id=emp.id, name=emp.name, role_name=role_name)
    finally:
        session.close()
