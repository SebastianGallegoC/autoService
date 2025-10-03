import sqlite3
import pytest
from autoservice.infra_sqlite import SQLiteRepository, DDL
from autoservice.services import AutoServiceManager


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    c.executescript(DDL)
    yield c
    c.close()


@pytest.fixture
def repo(conn):
    return SQLiteRepository(conn)


@pytest.fixture
def transactional_repo(repo, conn):
    conn.execute("BEGIN")
    try:
        yield repo
    finally:
        conn.rollback()


class FakeClock:
    def __init__(self, fixed): self._fixed = fixed
    def now(self): return self._fixed


class SpyEmail:
    def __init__(self, should_fail=False):
        self.sent = []
        self.should_fail = should_fail
    def send(self, to, subject, body):
        if self.should_fail:
            raise RuntimeError("smtp down")
        self.sent.append((to, subject, body))


@pytest.fixture
def fake_clock():
    import datetime as dt
    return FakeClock(dt.datetime(2025, 1, 1, 9, 0, 0))


@pytest.fixture
def spy_email():
    return SpyEmail()


@pytest.fixture
def svc(transactional_repo, spy_email, fake_clock):
    return AutoServiceManager(transactional_repo, spy_email, fake_clock)
