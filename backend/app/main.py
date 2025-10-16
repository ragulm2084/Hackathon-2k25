from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from .config import get_settings
from .database import Base, engine, SessionLocal
from .security import get_password_hash
from . import models
from .routers import auth, monitor, alerts, statistics, videos, notify
from .routers import ws as ws_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Seed admin user if not exists
    settings = get_settings()
    db: Session = SessionLocal()
    try:
        admin = db.query(models.User).filter(models.User.email == settings.ADMIN_EMAIL).first()
        if not admin:
            admin = models.User(
                name=settings.ADMIN_NAME,
                role="admin",
                email=settings.ADMIN_EMAIL,
                password_hash=get_password_hash(settings.ADMIN_PASSWORD),
            )
            db.add(admin)
            db.commit()
    finally:
        db.close()

    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Shop Floor Safety Monitoring API", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router)
    app.include_router(monitor.router)
    app.include_router(alerts.router)
    app.include_router(statistics.router)
    app.include_router(videos.router)
    app.include_router(notify.router)
    app.include_router(ws_router.router)

    # Serve snapshots as static files
    app.mount(
        "/snapshots",
        StaticFiles(directory=get_settings().SNAPSHOT_DIR),
        name="snapshots",
    )

    @app.get("/healthz")
    async def healthz():
        return {"status": "ok"}

    return app


app = create_app()
