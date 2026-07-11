from __future__ import annotations

from pathlib import Path
from shutil import copy2

import pytest

from main import app
from utils import xml_handler


@pytest.fixture()
def client():
    from fastapi.testclient import TestClient

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def isolated_catalog(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    source_catalog = xml_handler.CATALOG_PATH
    temp_catalog = tmp_path / "catalog.xml"
    copy2(source_catalog, temp_catalog)
    monkeypatch.setattr(xml_handler, "CATALOG_PATH", temp_catalog)
    yield
