"""
Uruchom ten skrypt raz, żeby dodać loginy i hasła do pracowników.
Użycie: python setup_credentials.py
"""
import hashlib
from database.connection import get_session
from database.models import Employee

CREDENTIALS = [
    {"id": 1, "login": "roman",   "password": "roman123"},
    {"id": 2, "login": "natalia", "password": "natalia123"},
    {"id": 3, "login": "jan",     "password": "jan123"},
    {"id": 4, "login": "anna",    "password": "anna123"},
]


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def setup():
    session = get_session()
    try:
        for cred in CREDENTIALS:
            emp = session.query(Employee).filter(Employee.id == cred["id"]).first()
            if emp:
                emp.login    = cred["login"]
                emp.password = hash_password(cred["password"])
                print(f"✓  {emp.name:10}  login: {cred['login']:10}  hasło: {cred['password']}")
            else:
                print(f"✗  Pracownik id={cred['id']} nie istnieje")
        session.commit()
        print("\nGotowe! Możesz się teraz zalogować.")
    except Exception as e:
        session.rollback()
        print(f"Błąd: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    setup()
