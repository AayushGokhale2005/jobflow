
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app import __version__
from app.api.v1 import api_router
from app.core.config import get_settings
from app.middleware.rate_limit import limiter

settings = get_settings()

@asynccontextmanager
async def lifespan(_: FastAPI):
    Path(settings.storage_local_path).mkdir(parents=True, exist_ok=True)
    yield

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="AI-powered job search operating system",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    # Cloudflare free Quick Tunnels (trycloudflare.com) when accessing this computer remotely
    allow_origin_regex=r"https://.*\.trycloudflare\.com",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
@limiter.limit(f"{settings.rate_limit_per_minute}/minute")
async def health(request: Request):
    return {"status": "ok", "service": settings.app_name, "version": __version__}

app.include_router(api_router, prefix=settings.api_v1_prefix)

@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    if settings.debug:
        return JSONResponse(status_code=500, content={"detail": str(exc)})
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
