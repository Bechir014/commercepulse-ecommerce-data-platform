import os

import pytest

from commercepulse.database.connection import database_is_healthy, get_engine

pytestmark = pytest.mark.integration


@pytest.mark.skipif(os.getenv("CP_RUN_INTEGRATION") != "1", reason="Set CP_RUN_INTEGRATION=1 with PostgreSQL running")
def test_postgresql_connection() -> None:
    assert database_is_healthy(get_engine())

