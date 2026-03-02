"""Backend package initializer.

This file makes the `backend` folder a proper Python package so that
relative imports (e.g. `from .models import ...`) work when running
`uvicorn backend.main:app` inside the project root.

No runtime behavior is implemented here; this file is intentionally
minimal.
"""

__all__ = ["main", "models", "services"]
