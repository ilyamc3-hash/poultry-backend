import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import config
from .database import Base, SessionLocal, engine
from .routers import admin, catalog, tests


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Идемпотентно создаём таблицы (удобно для первого деплоя).
    Base.metadata.create_all(engine)
    if config.AUTO_SEED:
        from .seed import seed_if_empty

        db = SessionLocal()
        try:
            count = seed_if_empty(db)
            if count:
                print(f"[startup] seeded {count} breeds")
        finally:
            db.close()
    yield


app = FastAPI(
    title="Справочник птицеводства API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(catalog.router)
app.include_router(tests.router)
app.include_router(admin.router)

# Голый URL /privacy перенаправляем на /privacy/ (StaticFiles требует слеш).
@app.get("/privacy", include_in_schema=False)
def privacy_redirect() -> RedirectResponse:
    return RedirectResponse(url="/privacy/")

# Голый URL /account-deletion перенаправляем на /account-deletion/.
@app.get("/account-deletion", include_in_schema=False)
def account_deletion_redirect() -> RedirectResponse:
    return RedirectResponse(url="/account-deletion/")

# Админ-панель — статический HTML, отдаётся тем же сервером по /admin.
_panel_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "admin-panel",
)
if os.path.isdir(_panel_dir):
    app.mount(
        "/admin",
        StaticFiles(directory=_panel_dir, html=True),
        name="admin",
    )

# Политика конфиденциальности — статический HTML по /privacy (152-ФЗ).
_privacy_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "privacy",
)
if os.path.isdir(_privacy_dir):
    app.mount(
        "/privacy",
        StaticFiles(directory=_privacy_dir, html=True),
        name="privacy",
    )

# Страница удаления аккаунта — для Google Play (требование Data safety).
_account_deletion_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "account-deletion",
)
if os.path.isdir(_account_deletion_dir):
    app.mount(
        "/account-deletion",
        StaticFiles(directory=_account_deletion_dir, html=True),
        name="account-deletion",
    )

# Веб-приложение (Flutter web) — статика на корне. Монтируется последним,
# чтобы API-роуты и /admin имели приоритет.
_web_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "web",
)
if os.path.isdir(_web_dir):
    app.mount("/", StaticFiles(directory=_web_dir, html=True), name="web")

