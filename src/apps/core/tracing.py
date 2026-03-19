import uuid
from contextvars import ContextVar

_trace_id_ctx: ContextVar[str] = ContextVar("trace_id", default="")


def set_trace_id(trace_id: str | None = None) -> str:
    tid = trace_id or uuid.uuid4().hex
    _trace_id_ctx.set(tid)
    return tid


def get_trace_id() -> str:
    return _trace_id_ctx.get() or ""
