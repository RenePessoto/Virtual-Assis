import logging

import pytest


@pytest.fixture(autouse=True)
def package_logger():
    """Undo any logging configuration made during a test."""
    logger = logging.getLogger('virtual_assis')
    saved = logger.handlers, logger.level, logger.propagate
    yield logger
    logger.handlers, logger.level, logger.propagate = saved
