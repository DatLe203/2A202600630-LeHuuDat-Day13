from __future__ import annotations

import os
from typing import Any

try:
    from langfuse import observe
    from langfuse import get_client

    class LangfuseContextWrapper:
        def update_current_trace(self, **kwargs: Any) -> None:
            try:
                client = get_client()
                if client:
                    client.update_current_trace(**kwargs)
            except Exception:
                pass

        def update_current_observation(self, **kwargs: Any) -> None:
            try:
                client = get_client()
                if client:
                    # Map usage_details to usage
                    if "usage_details" in kwargs:
                        kwargs["usage"] = kwargs.pop("usage_details")
                    
                    # Try to update both span and generation
                    try:
                        client.update_current_span(**kwargs)
                    except Exception:
                        pass
                    try:
                        client.update_current_generation(**kwargs)
                    except Exception:
                        pass
            except Exception:
                pass

    langfuse_context = LangfuseContextWrapper()

except ImportError:  # pragma: no cover
    def observe(*args: Any, **kwargs: Any):
        def decorator(func):
            return func
        return decorator

    class _DummyContext:
        def update_current_trace(self, **kwargs: Any) -> None:
            return None

        def update_current_observation(self, **kwargs: Any) -> None:
            return None

    langfuse_context = _DummyContext()


def tracing_enabled() -> bool:
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))
