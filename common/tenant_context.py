from contextvars import ContextVar
from uuid import UUID

_current_tenant_id: ContextVar[UUID | None] = ContextVar("current_tenant_id", default=None)

_current_user_role_context: ContextVar[bool | None] = ContextVar("current_user_role_context", default=False)

def set_current_tenant(tenant_id: UUID) -> None:
    _current_tenant_id.set(tenant_id)

def get_current_tenant() -> UUID | None:
    return _current_tenant_id.get()

def clear_current_tenant() -> None:
    _current_tenant_id.set(None)

def set_current_user_role_context(role: str) -> None:
    _current_user_role_context.set(role)

def get_current_user_role_context() -> str | None:
    return _current_user_role_context.get()

    