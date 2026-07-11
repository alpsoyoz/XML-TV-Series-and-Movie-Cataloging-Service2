from __future__ import annotations


XML_HEADERS = {"Accept": "application/xml"}
XML_BODY_HEADERS = {"Accept": "application/xml", "Content-Type": "application/xml"}


def test_get_items_returns_xml(client):
    response = client.get("/api/v1/items", headers=XML_HEADERS)
    assert response.status_code == 200
    assert "application/xml" in response.headers["content-type"]
    assert "<items>" in response.text


def test_get_items_with_filters(client):
    response = client.get(
        "/api/v1/items?kind=movie&genre=Thriller&minRating=8.0&sort=imdbRating&order=desc",
        headers=XML_HEADERS,
    )
    assert response.status_code == 200
    assert "<items>" in response.text


def test_get_items_invalid_query_param(client):
    response = client.get("/api/v1/items?order=down", headers=XML_HEADERS)
    assert response.status_code == 400
    assert "<code>invalid_query_param</code>" in response.text


def test_get_single_item_ok(client):
    response = client.get("/api/v1/items/mov-0001", headers=XML_HEADERS)
    assert response.status_code == 200
    assert "<item>" in response.text


def test_get_single_item_404(client):
    response = client.get("/api/v1/items/mov-does-not-exist", headers=XML_HEADERS)
    assert response.status_code == 404
    assert "<code>not_found</code>" in response.text


def test_get_single_item_accepts_default_wildcard_accept(client):
    response = client.get("/api/v1/items/mov-0001")
    assert response.status_code == 200
    assert "<item>" in response.text


def test_create_item_and_duplicate(client):
    payload = (
        "<movie id='mov-test-5001'>"
        "<title>Test Movie</title>"
        "<originalLanguage>English</originalLanguage>"
        "<genre>Drama</genre>"
        "<releaseYear>2020</releaseYear>"
        "<imdbRating>8.1</imdbRating>"
        "<country>USA</country>"
        "<synopsis>Test synopsis first sentence. Test synopsis second sentence.</synopsis>"
        "<cast>"
        "<actor id='actor-test-5001-1'><name>Actor One</name><role>Lead</role></actor>"
        "</cast>"
        "</movie>"
    )
    created = client.post("/api/v1/items", headers=XML_BODY_HEADERS, content=payload)
    assert created.status_code == 201
    assert "<created>" in created.text

    duplicate = client.post("/api/v1/items", headers=XML_BODY_HEADERS, content=payload)
    assert duplicate.status_code == 400
    assert "<code>duplicate_id</code>" in duplicate.text


def test_create_item_invalid_xml(client):
    response = client.post("/api/v1/items", headers=XML_BODY_HEADERS, content="<movie>")
    assert response.status_code == 400
    assert "<code>malformed_xml</code>" in response.text


def test_create_item_xsd_violation(client):
    payload = (
        "<movie id='mov-test-5002'>"
        "<title>Bad Rating</title>"
        "<originalLanguage>English</originalLanguage>"
        "<genre>Drama</genre>"
        "<releaseYear>2020</releaseYear>"
        "<imdbRating>11.0</imdbRating>"
        "<country>USA</country>"
        "<synopsis>Bad rating should fail validation. Second sentence here.</synopsis>"
        "<cast>"
        "<actor id='actor-test-5002-1'><name>Actor One</name><role>Lead</role></actor>"
        "</cast>"
        "</movie>"
    )
    response = client.post("/api/v1/items", headers=XML_BODY_HEADERS, content=payload)
    assert response.status_code == 400
    assert "<code>schema_validation_failed</code>" in response.text


def test_patch_item_ok(client):
    payload = "<patch><imdbRating>8.8</imdbRating><synopsis>Updated one. Updated two.</synopsis></patch>"
    response = client.patch("/api/v1/items/mov-0001", headers=XML_BODY_HEADERS, content=payload)
    assert response.status_code == 200
    assert "<updated>" in response.text


def test_patch_item_invalid_field(client):
    payload = "<patch><cast>Not allowed</cast></patch>"
    response = client.patch("/api/v1/items/mov-0001", headers=XML_BODY_HEADERS, content=payload)
    assert response.status_code == 400
    assert "<code>invalid_patch_field</code>" in response.text


def test_patch_item_violates_xsd(client):
    payload = "<patch><imdbRating>99.0</imdbRating></patch>"
    response = client.patch("/api/v1/items/mov-0001", headers=XML_BODY_HEADERS, content=payload)
    assert response.status_code == 400
    assert "<code>schema_validation_failed</code>" in response.text


def test_patch_item_not_found(client):
    payload = "<patch><title>Missing item</title></patch>"
    response = client.patch("/api/v1/items/mov-does-not-exist", headers=XML_BODY_HEADERS, content=payload)
    assert response.status_code == 404
    assert "<code>not_found</code>" in response.text


def test_delete_item(client):
    payload = (
        "<movie id='mov-test-5003'>"
        "<title>Delete Me</title>"
        "<originalLanguage>English</originalLanguage>"
        "<genre>Action</genre>"
        "<releaseYear>2018</releaseYear>"
        "<imdbRating>7.4</imdbRating>"
        "<country>USA</country>"
        "<synopsis>Delete test first sentence. Delete test second sentence.</synopsis>"
        "<cast>"
        "<actor id='actor-test-5003-1'><name>Actor One</name><role>Lead</role></actor>"
        "</cast>"
        "</movie>"
    )
    create_res = client.post("/api/v1/items", headers=XML_BODY_HEADERS, content=payload)
    assert create_res.status_code == 201
    delete_res = client.delete("/api/v1/items/mov-test-5003", headers=XML_HEADERS)
    assert delete_res.status_code == 200
    assert "<deleted>" in delete_res.text


def test_get_queries(client):
    response = client.get("/api/v1/queries", headers=XML_HEADERS)
    assert response.status_code == 200
    assert "<query name=\"spanish_movies\">" in response.text


def test_get_report(client):
    response = client.get("/api/v1/report", headers=XML_HEADERS)
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
