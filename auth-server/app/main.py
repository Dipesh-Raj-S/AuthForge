from fastapi import FastAPI
from app.config import settings
from starlette.middleware.sessions import SessionMiddleware
from app.routers.auth import router as auth_router

app=FastAPI(title=settings.app_name,description="OAuth 2.0 and OpenID Connect Authorization Server", version=settings.app_version)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret,
    same_site="lax",
    https_only=settings.session_https_only,
    max_age=settings.session_max_age,
)
app.include_router(auth_router)

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service":settings.app_name
    }