from fastapi import APIRouter, HTTPException, Request

from models import LoginRequest
from security import verify_password
from database import get_user_by_username

router = APIRouter()


@router.post("/login")
def login(login_request: LoginRequest, request: Request):
    user = get_user_by_username(
        login_request.username
    )

    if user is None:
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")

    senha_valida = verify_password(login_request.password, user["password_hash"])

    if senha_valida is False:
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")

    request.session["user_id"] = user["user_id"]

    return{
        "message": "Login feito com sucesso."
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