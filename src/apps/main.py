import traceback

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from scalar_fastapi import Layout, Theme, get_scalar_api_reference

from .access_log.router import router as access_log_router
from .bluetooth.router import router as bluetooth_router
from .core.exceptions import AppError
from .core.logger import setup_logger
from .core.security import install_device_auth
from .core.tracing import get_trace_id, set_trace_id
from .devices.router import router as devices_router
from .hotel_keys.router import router as hotel_keys_router
from .integration.router import router as integration_router
from .nfc.router import router as nfc_router
from .qr_access.router import router as qr_access_router
from .transit.router import router as transit_router
from .wallet.router import router as wallet_router

logger = setup_logger(__name__)

app = FastAPI(
    title="Aila Companion API",
    description="Digital wallet, key, and pass management service for Aila",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Trace-ID"],
)


# Global AppError handler
@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "trace_id": get_trace_id(),
            }
        },
    )


# Global unhandled exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"[Global Error] {request.method} {request.url}")
    logger.error(f"Detail: {str(exc)}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Internal Server Error",
                "details": {},
                "trace_id": get_trace_id(),
            }
        },
    )


# Tracing middleware
@app.middleware("http")
async def add_tracing_id(request: Request, call_next):
    logger.info(f"{request.method} {request.url}")
    trace_id = request.headers.get("X-Trace-ID")
    trace_id = set_trace_id(trace_id)
    response = await call_next(request)
    response.headers["X-Trace-ID"] = trace_id
    return response


# Device-facing routers
app.include_router(devices_router, prefix="/api/v1/devices")
app.include_router(wallet_router, prefix="/api/v1/wallet")
app.include_router(hotel_keys_router, prefix="/api/v1/hotel-keys")
app.include_router(transit_router, prefix="/api/v1/transit")
app.include_router(qr_access_router, prefix="/api/v1/qr-access")
app.include_router(nfc_router, prefix="/api/v1/nfc")
app.include_router(bluetooth_router, prefix="/api/v1/bluetooth")
app.include_router(access_log_router, prefix="/api/v1/access-log")

# Service-to-service integration router (API key auth)
app.include_router(integration_router, prefix="/internal/v1")

# Install device auth middleware (must be after routers are registered)
install_device_auth(app)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)


@app.get("/")
def root():
    return {"message": "Welcome to Aila Companion API"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/scalar", include_in_schema=False, response_class=HTMLResponse)
async def scalar_docs():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Aila Companion API Reference",
        persist_auth=True,
        dark_mode=False,
        layout=Layout.MODERN,
        theme=Theme.KEPLER,
    )
