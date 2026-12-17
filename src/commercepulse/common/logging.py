"""Consistent application logging."""

import logging


def configure_logging(level: str = "INFO") -> None:
    """Configure concise structured-like logs for local execution."""
    logging.basicConfig(
        level=level.upper(),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        force=True,
    )

