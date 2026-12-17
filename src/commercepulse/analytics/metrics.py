"""Business-metrics snapshot generation."""

import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from sqlalchemy import Engine

from commercepulse.analytics.queries import OVERVIEW_SQL, fetch_one


def _json_default(value: object) -> str | float:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value)


def generate_metrics_snapshot(engine: Engine, destination: Path) -> dict[str, object]:
    """Write a traceable local snapshot sourced from the analytical warehouse."""
    metrics = fetch_one(engine, OVERVIEW_SQL)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(metrics, indent=2, default=_json_default), encoding="utf-8")
    return metrics

