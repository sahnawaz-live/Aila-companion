from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Callable

import jwt
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from starlette.routing import Match

from apps.core.config import settings
from apps.core.tracing import get_trace_id


def create_device_token(device_id: str, user_id: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "device_id": device_id,
        "user_id": user_id,
        "iat": now,
        "exp": now + timedelta(days=settings.DEVICE_TOKEN_EXPIRY_DAYS),
        "type": "device",
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_device_token(token: str) -> dict[str, Any]:
    return jwt.decode(
        token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
    )


def device_protected(handler: Callable[..., Any]) -> Callable[..., Any]:
    setattr(handler, "__device_protected__", True)
    return handler


async def require_device(request: Request) -> dict[str, Any]:
    auth = request.headers.get("Authorization") or ""
    token = auth.split(" ", 1)[1].strip() if auth.startswith("Bearer ") else ""
    if not token:
        from apps.core.exceptions import AuthenticationError

        raise AuthenticationError("Missing device Bearer token")

    try:
        payload = decode_device_token(token)
    except jwt.ExpiredSignatureError:
        from apps.core.exceptions import AuthenticationError

        raise AuthenticationError("Device token expired")
    except jwt.InvalidTokenError:
        from apps.core.exceptions import AuthenticationError

        raise AuthenticationError("Invalid device token")

    if payload.get("type") != "device":
        from apps.core.exceptions import AuthenticationError

        raise AuthenticationError("Invalid token type")

    request.state.device_id = payload["device_id"]
    request.state.user_id = payload["user_id"]
    request.state.device_token_payload = payload
    return payload


def require_integration_key(request: Request) -> None:
    api_key = request.headers.get("X-API-Key") or ""
    if not api_key or api_key != settings.INTEGRATION_API_KEY:
        from apps.core.exceptions import AuthenticationError

        raise AuthenticationError("Invalid integration API key")


def install_device_auth(app: FastAPI) -> None:
    protected_routes: list[APIRoute] = []
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        endpoint = getattr(route, "endpoint", None)
        if getattr(endpoint, "__device_protected__", False):
            protected_routes.append(route)

    async def device_auth_middleware(
        request: Request, call_next: Callable[..., Any]
    ):
        from apps.core.exceptions import AppError

        try:
            if request.method == "OPTIONS":
                return await call_next(request)

            path = request.url.path
            if path.startswith("/internal/"):
                require_integration_key(request)
                return await call_next(request)

            for route in protected_routes:
                match, _ = route.matches(request.scope)
                if match == Match.FULL:
                    await require_device(request)
                    return await call_next(request)

            return await call_next(request)
        except AppError as e:
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "error": {
                        "code": e.error_code,
                        "message": e.message,
                        "details": e.details,
                        "trace_id": get_trace_id(),
                    }
                },
            )

    app.middleware("http")(device_auth_middleware)
