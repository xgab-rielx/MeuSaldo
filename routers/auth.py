from fastapi import APIRouter, HTTPException, Request

from models import LoginRequest
from security import verify_password
from database import (
    get_user_by_username,
    count_failed_logins,
    register_failed_login,
    clear_failed_login,
)

router = APIRouter()

MAX_ATTEMPTS = 5
LOCK_MINUTES = 15

@router.post("/login")
def login(login_request: LoginRequest, request: Request):
    username = login_request.username

    if count_failed_logins(username, LOCK_MINUTES) >= MAX_ATTEMPTS:
        raise HTTPException(
            status_code=429, 
            detail=f"Muitas tentativas. Tente novamente em {LOCK_MINUTES} minutos.",
        )

    user = get_user_by_username(username)

    if user is None or not verify_password(login_request.password, user["password_hash"]):
        register_failed_login(username)
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")

    clear_failed_login(username)
    request.session["user_id"] = user["user_id"]

    return {
        "message": "Login feito com sucesso.",
    }


@router.post("/logout")
def logout(request: Request):
    request.session.clear()

    return {
        "message": "Logout feito com sucesso."
    }


@router.get("/session")
def valid_session(request: Request):
    user_id = request.session.get("user_id")

    if user_id is None:
        raise HTTPException(status_code=401, detail="Sessão inativa.")

    return {
        "message": "Há uma sessão válida."
    }