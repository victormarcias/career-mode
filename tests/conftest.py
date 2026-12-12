"""Fixtures: every test gets its own empty database, created like a real start."""

import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, Protocol

import pytest
import uvicorn
from app.database import make_engine
from app.main import LOCAL_HOSTS, create_app
from fastapi.testclient import TestClient
from sqlalchemy import CursorResult, text

Json = dict[str, Any]


class MakeCompany(Protocol):
    def __call__(
        self, name: str = ..., companyType: str = ..., **extra: Any
    ) -> Json: ...


class MakeKind(Protocol):
    def __call__(self, name: str = ..., **extra: Any) -> Json: ...


class MakeEvent(Protocol):
    def __call__(self, **fields: Any) -> Json: ...


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


@pytest.fixture
def env_path(tmp_path: Path) -> Path:
    """A throwaway .env, so no test ever touches the real one."""
    return tmp_path / ".env"


@pytest.fixture
def client(db_path: Path, env_path: Path) -> Iterator[TestClient]:
    """The app in-process (no network). Its lifespan runs, so the tables are created
    too."""
    with TestClient(
        create_app(
            db_path, allowed_hosts=LOCAL_HOSTS + ("testserver",), env_path=env_path
        )
    ) as c:
        yield c


@pytest.fixture
def sql(
    client: TestClient, db_path: Path
) -> Iterator[Callable[..., CursorResult[Any]]]:
    """Raw SQL against the same database, to check what the schema itself enforces."""
    engine = make_engine(db_path)

    def run(statement: str, **params: Any) -> CursorResult[Any]:
        with engine.begin() as conn:
            return conn.execute(text(statement), params)

    yield run
    engine.dispose()


@pytest.fixture
def live_server(db_path: Path) -> Iterator[tuple[int, Path]]:
    """A real server on a free port, for what only a real socket can show (raw paths,
    streaming)."""
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(db_path), host="127.0.0.1", port=0, log_level="warning"
        )
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 10
    while not server.started and time.time() < deadline:
        time.sleep(0.02)
    assert server.started, "the test server did not start"
    yield server.servers[0].sockets[0].getsockname()[1], db_path
    server.should_exit = True
    thread.join(5)


# ----- small helpers that create things through the API -----


@pytest.fixture
def make_company(client: TestClient) -> MakeCompany:
    def make(name: str = "Acme", companyType: str = "agency", **extra: Any) -> Json:
        r = client.post(
            "/api/companies", json={"name": name, "companyType": companyType, **extra}
        )
        assert r.status_code == 201, r.text
        return r.json()

    return make


@pytest.fixture
def make_agency(make_company: MakeCompany) -> MakeKind:
    def make(name: str = "Acme", **extra: Any) -> Json:
        return make_company(name, "agency", **extra)

    return make


@pytest.fixture
def make_client(make_company: MakeCompany) -> MakeKind:
    def make(name: str = "Big Client", **extra: Any) -> Json:
        return make_company(name, "client", **extra)

    return make


@pytest.fixture
def make_event(client: TestClient) -> MakeEvent:
    def make(**fields: Any) -> Json:
        fields.setdefault("date", "2026-10-08")
        fields.setdefault("event", "note")
        r = client.post("/api/events", json=fields)
        assert r.status_code == 201, r.text
        return r.json()

    return make
