import os
import tempfile

# Mora biti prije importa apl: main.py cita DATABASE_URL pri importu

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")

import fakeredis  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402


@pytest.fixture(autouse=True)
def clean_database():
    main.Base.metadata.drop_all(main.engine)
    main.Base.metadata.create_all(main.engine)

@pytest.fixture
def redis_server(monkeypatch):
    server = fakeredis.FakeServer()
    fake = fakeredis.FakeRedis(server=server, decode_responses=True)
    monkeypatch.setattr(main, "redis_client", fake)
    return server

@pytest.fixture
def client(redis_server):
    return TestClient(main.app)

