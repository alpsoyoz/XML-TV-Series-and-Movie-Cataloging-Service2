from __future__ import annotations

from fastapi.testclient import TestClient

from main import app


def _schema() -> dict:
    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        return response.json()


def test_openapi_items_get_200_is_xml_only():
    schema = _schema()
    content = schema["paths"]["/api/v1/items"]["get"]["responses"]["200"]["content"]
    assert "application/xml" in content
    assert "application/json" not in content


def test_openapi_items_get_has_no_422():
    schema = _schema()
    responses = schema["paths"]["/api/v1/items"]["get"]["responses"]
    assert "422" not in responses


def test_openapi_report_get_200_is_html():
    schema = _schema()
    content = schema["paths"]["/api/v1/report"]["get"]["responses"]["200"]["content"]
    assert "text/html" in content
    assert "application/json" not in content


def test_openapi_patch_request_body_xml_only():
    schema = _schema()
    rb = schema["paths"]["/api/v1/items/{item_id}"]["patch"]["requestBody"]["content"]
    assert "application/xml" in rb
    assert "application/json" not in rb


def test_openapi_post_items_request_body_xml_only():
    schema = _schema()
    rb = schema["paths"]["/api/v1/items"]["post"]["requestBody"]["content"]
    assert "application/xml" in rb
    assert "application/json" not in rb


def test_openapi_queries_get_200_is_xml():
    schema = _schema()
    content = schema["paths"]["/api/v1/queries"]["get"]["responses"]["200"]["content"]
    assert "application/xml" in content
    assert "application/json" not in content
