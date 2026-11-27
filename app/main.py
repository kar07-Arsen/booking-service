from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from app.core.config import settings
from app.core.limiter import limiter
from app.modules.auth.router import router as auth_router
from app.modules.admin.router import router as admin_router
from app.modules.rooms.router import router as rooms_router
from app.modules.bookings.router import router as bookings_router

app = FastAPI(title=settings.APP_NAME)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(rooms_router)
app.include_router(bookings_router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}