from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os
from starlette.middleware.sessions import SessionMiddleware

from routers import auth, spendings

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["SESSION_SECRET"],
    https_only=os.environ["SESSION_COOKIE_SECURE"].lower() == "true",
    same_site="lax",
    max_age=60 * 60 * 24 * 7,
)

app.include_router(auth.router)
app.include_router(spendings.router)

app.mount("/app", StaticFiles(directory="static", html=True), name="static")
