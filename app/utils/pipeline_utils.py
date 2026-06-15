"""Shared pipeline utilities."""

import json
from typing import Any

from zenml import step


@step(enable_cache=False, enable_step_logs=True)
def log_result(result: dict[str, Any]) -> None:
    """Log pipeline result to stdout."""
    print(json.dumps(result, indent=2, ensure_ascii=False))
