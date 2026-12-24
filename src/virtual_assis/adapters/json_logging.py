"""Structured logging: one JSON object per line."""

import json
import logging
from datetime import UTC, datetime
from typing import TextIO

# Extra fields that may be written; anything else is ignored.
FIELDS = ('command', 'reason')


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            'timestamp': datetime.fromtimestamp(record.created, UTC).isoformat(),
            'level': record.levelname,
            'event': record.getMessage(),
        }
        entry |= {name: vars(record)[name] for name in FIELDS if name in vars(record)}
        return json.dumps(entry)


def configure_logging(level: str, stream: TextIO) -> None:
    """Send the application's own events to the stream, from the given level up."""
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger('virtual_assis')
    logger.handlers = [handler]
    logger.propagate = False
    logger.setLevel(logging.getLevelNamesMapping().get(level.upper(), logging.WARNING))
