from __future__ import annotations

import requests
from fastapi import APIRouter, Query, Request, Response

from utils.xml_handler import (
    AppError,
    append_item,
    apply_xslt_report,
    delete_item,
    get_item_by_id,
    import_external_movie,
    list_items,
    run_named_queries,
    update_item,
    xml_error_response,
)

router = APIRouter(prefix="/api/v1")

_XML_CONTRACT_NOTE = (
    "**XML contract:** `Accept: application/xml` is required. "
    "For `POST` and `PATCH`, `Content-Type: application/xml` with a raw XML body is required."
)

_XML_ERROR_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<error>
  <code>invalid_accept_header</code>
  <message>Accept header must include application/xml.</message>
</error>"""

_XML_NOT_FOUND_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<error>
  <code>not_found</code>
  <message>Item 'mov-xxxx' was not found.</message>
</error>"""

_XML_ITEMS_200_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<items>
  <movie id="mov-0001">
    <title>Example Movie</title>
    <imdbRating>8.5</imdbRating>
  </movie>
  <tvShow id="ser-0001">
    <title>Example Series</title>
    <imdbRating>9.0</imdbRating>
  </tvShow>
</items>"""

_XML_ITEM_200_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<item>
  <movie id="mov-0001">
    <title>The Prestige</title>
    <originalLanguage>English</originalLanguage>
    <genre>Mystery</genre>
    <releaseYear>2006</releaseYear>
    <imdbRating>8.5</imdbRating>
    <country>USA</country>
    <synopsis>Two rival magicians in Victorian London.</synopsis>
    <cast>
      <actor id="actor-demo-1"><name>Christian Bale</name><role>Alfred Borden</role></actor>
    </cast>
  </movie>
</item>"""

_XML_CREATED_201_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<created>
  <movie id="mov-demo-1001">
    <title>The Prestige</title>
    <originalLanguage>English</originalLanguage>
    <genre>Mystery</genre>
    <releaseYear>2006</releaseYear>
    <imdbRating>8.5</imdbRating>
    <country>USA</country>
    <synopsis>Two rival magicians push their obsession with illusion to dangerous limits.</synopsis>
    <cast>
      <actor id="actor-demo-1001-1"><name>Christian Bale</name><role>Alfred Borden</role></actor>
    </cast>
  </movie>
</created>"""

_XML_UPDATED_200_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<updated>
  <movie id="mov-0001">
    <title>The Prestige</title>
    <imdbRating>8.9</imdbRating>
    <synopsis>Updated synopsis first sentence. Updated synopsis second sentence.</synopsis>
  </movie>
</updated>"""

_XML_DELETED_200_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<deleted>
  <id>mov-demo-1001</id>
</deleted>"""

_XML_QUERIES_200_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<queries>
  <query name="spanish_movies">
    <xpath>./movies/movie[originalLanguage='Spanish']</xpath>
    <results count="2">
      <item id="mov-xxxx" kind="movie">
        <title>Example</title>
        <imdbRating>8.0</imdbRating>
      </item>
    </results>
  </query>
</queries>"""

_XML_ITEM_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<movie id="mov-demo-1001">
  <title>The Prestige</title>
  <originalLanguage>English</originalLanguage>
  <genre>Mystery</genre>
  <releaseYear>2006</releaseYear>
  <imdbRating>8.5</imdbRating>
  <country>USA</country>
  <synopsis>Two rival magicians push their obsession with illusion to dangerous limits in Victorian London. Their escalating feud reveals the human cost of ambition and the price of a perfect trick.</synopsis>
  <cast>
    <actor id="actor-demo-1001-1"><name>Christian Bale</name><role>Alfred Borden</role></actor>
    <actor id="actor-demo-1001-2"><name>Hugh Jackman</name><role>Robert Angier</role></actor>
  </cast>
</movie>"""

_XML_PATCH_EXAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<patch>
  <imdbRating>8.9</imdbRating>
  <synopsis>Updated synopsis text.</synopsis>
</patch>"""


def _xml_response(
    description: str,
    example: str | None = None,
) -> dict:
    body: dict = {"description": description, "content": {"application/xml": {"schema": {"type": "string"}}}}
    if example is not None:
        body["content"]["application/xml"]["example"] = example
    return body


_XML_RESPONSES = {
    200: _xml_response("Successful XML response"),
    201: _xml_response("Resource created"),
    400: _xml_response("Bad request (invalid Accept, Content-Type, XML, or query parameters)", _XML_ERROR_EXAMPLE),
    404: _xml_response("Resource not found", _XML_NOT_FOUND_EXAMPLE),
    500: _xml_response("Internal server error"),
}


def _assert_xml_headers(request: Request) -> None:
    accept = request.headers.get("accept", "")
    if "application/xml" not in accept and "*/*" not in accept:
        raise AppError(400, "invalid_accept_header", "Accept header must include application/xml.")


@router.get(
    "/items",
    tags=["Public Catalog"],
    response_class=Response,
    summary="List catalog items (XML)",
    description=f"{_XML_CONTRACT_NOTE}\n\nReturns `<items>` with zero or more `<movie>` / `<tvShow>` elements. "
    "Optional query parameters filter and sort server-side.",
    responses={
        200: _xml_response("XML document root `<items>` with matching entries", _XML_ITEMS_200_EXAMPLE),
        400: _XML_RESPONSES[400],
        500: _XML_RESPONSES[500],
    },
)
def get_items(
    request: Request,
    minRating: float | None = Query(
        default=None,
        description="Minimum IMDb rating (inclusive).",
        examples=[8.0, 8.5],
    ),
    genre: str | None = Query(
        default=None,
        description="Exact genre match. One of: Thriller, Mystery, Drama, Action.",
        examples=["Thriller", "Mystery"],
    ),
    language: str | None = Query(
        default=None,
        description="Exact match on `originalLanguage` (case-insensitive).",
        examples=["English", "Spanish"],
    ),
    country: str | None = Query(
        default=None,
        description="Exact match on `country` for **movies only**; TV rows are omitted when this is set.",
        examples=["USA", "South Korea"],
    ),
    year: int | None = Query(default=None, description="Exact `releaseYear`.", examples=[2010, 2019]),
    minYear: int | None = Query(default=None, description="Minimum release year (inclusive).", examples=[2010]),
    maxYear: int | None = Query(default=None, description="Maximum release year (inclusive).", examples=[2024]),
    kind: str | None = Query(
        default=None,
        description="Which items to include: `all` (default), `movie`, or `tvShow`.",
        examples=["all", "movie", "tvShow"],
    ),
    sort: str | None = Query(
        default=None,
        description="Sort field: `imdbRating`, `releaseYear`, or `title`.",
        examples=["imdbRating", "title"],
    ),
    order: str | None = Query(
        default=None,
        description="Sort order when `sort` is set: `asc` or `desc` (default `desc`).",
        examples=["desc", "asc"],
    ),
) -> Response:
    try:
        _assert_xml_headers(request)
        payload = list_items(
            min_rating=minRating,
            genre=genre,
            language=language,
            country=country,
            year=year,
            min_year=minYear,
            max_year=maxYear,
            kind=kind,
            sort_field=sort,
            sort_order=order,
        )
        return Response(content=payload, media_type="application/xml")
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.get(
    "/items/{item_id}",
    tags=["Public Catalog"],
    response_class=Response,
    summary="Get one item by id (XML)",
    description=f"{_XML_CONTRACT_NOTE}\n\nReturns `<item>` wrapping a single `<movie>` or `<tvShow>`.",
    responses={
        200: _xml_response("XML document root `<item>`", _XML_ITEM_200_EXAMPLE),
        400: _XML_RESPONSES[400],
        404: _XML_RESPONSES[404],
        500: _XML_RESPONSES[500],
    },
)
def get_item(request: Request, item_id: str) -> Response:
    try:
        _assert_xml_headers(request)
        payload = get_item_by_id(item_id)
        return Response(content=payload, media_type="application/xml")
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.post(
    "/items",
    tags=["Admin Operations"],
    response_class=Response,
    summary="Create item (XML body)",
    description=f"{_XML_CONTRACT_NOTE}\n\nBody must be a full `<movie>` or `<tvShow>` element valid against the project XSD.",
    responses={
        201: _xml_response("XML document root `<created>` with the new element", _XML_CREATED_201_EXAMPLE),
        400: _XML_RESPONSES[400],
        500: _XML_RESPONSES[500],
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/xml": {
                    "schema": {"type": "string", "format": "xml"},
                    "example": _XML_ITEM_EXAMPLE,
                }
            },
        }
    },
)
async def create_item(request: Request) -> Response:
    try:
        _assert_xml_headers(request)
        if "application/xml" not in request.headers.get("content-type", ""):
            raise AppError(400, "invalid_content_type", "Content-Type must be application/xml.")
        body = await request.body()
        payload = append_item(body)
        return Response(content=payload, media_type="application/xml", status_code=201)
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.delete(
    "/items/{item_id}",
    tags=["Admin Operations"],
    response_class=Response,
    summary="Delete item by id (XML)",
    description=_XML_CONTRACT_NOTE,
    responses={
        200: _xml_response("XML document root `<deleted>` with removed id", _XML_DELETED_200_EXAMPLE),
        400: _XML_RESPONSES[400],
        404: _XML_RESPONSES[404],
        500: _XML_RESPONSES[500],
    },
)
def remove_item(request: Request, item_id: str) -> Response:
    try:
        _assert_xml_headers(request)
        payload = delete_item(item_id)
        return Response(content=payload, media_type="application/xml")
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.patch(
    "/items/{item_id}",
    tags=["Admin Operations"],
    response_class=Response,
    summary="Partial update (XML patch body)",
    description=f"{_XML_CONTRACT_NOTE}\n\nBody root must be `<patch>` with allowed leaf elements: "
    "`title`, `originalLanguage`, `genre`, `releaseYear`, `imdbRating`, `country`, `synopsis`.",
    responses={
        200: _xml_response("XML document root `<updated>` with the modified element", _XML_UPDATED_200_EXAMPLE),
        400: _XML_RESPONSES[400],
        404: _XML_RESPONSES[404],
        500: _XML_RESPONSES[500],
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/xml": {
                    "schema": {"type": "string", "format": "xml"},
                    "example": _XML_PATCH_EXAMPLE,
                }
            },
        }
    },
)
async def patch_item(request: Request, item_id: str) -> Response:
    try:
        _assert_xml_headers(request)
        if "application/xml" not in request.headers.get("content-type", ""):
            raise AppError(400, "invalid_content_type", "Content-Type must be application/xml.")
        body = await request.body()
        payload = update_item(item_id, body)
        return Response(content=payload, media_type="application/xml")
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.post(
    "/external-import",
    tags=["External Integration"],
    response_class=Response,
    summary="Import from external JSON API (XML response)",
    description=f"{_XML_CONTRACT_NOTE}\n\nFetches a sample post from JSONPlaceholder, maps it to a `<movie>`, validates against XSD, and persists.",
    responses={
        201: _xml_response("Same shape as create: `<created>` with new `<movie>`", _XML_CREATED_201_EXAMPLE),
        400: _XML_RESPONSES[400],
        500: _XML_RESPONSES[500],
    },
)
def external_import(request: Request) -> Response:
    try:
        _assert_xml_headers(request)
        response = requests.get("https://jsonplaceholder.typicode.com/posts/1", timeout=10)
        response.raise_for_status()
        payload = import_external_movie(response.json())
        return Response(content=payload, media_type="application/xml", status_code=201)
    except requests.RequestException as exc:
        return Response(
            content=xml_error_response("external_service_error", f"External API failed: {exc}"),
            status_code=500,
            media_type="application/xml",
        )
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.get(
    "/report",
    tags=["Reporting"],
    response_class=Response,
    summary="HTML dashboard (XSLT)",
    description=f"{_XML_CONTRACT_NOTE}\n\n**Success (200)** returns `text/html` from XSLT. **Errors** return `application/xml` `<error>`.",
    responses={
        200: {
            "description": "HTML page generated by XSLT (`text/html`)",
            "content": {"text/html": {"schema": {"type": "string"}, "example": "<!DOCTYPE html><html>...</html>"}},
        },
        400: _XML_RESPONSES[400],
        500: _XML_RESPONSES[500],
    },
)
def get_report(request: Request) -> Response:
    try:
        _assert_xml_headers(request)
        payload = apply_xslt_report()
        return Response(content=payload, media_type="text/html")
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")


@router.get(
    "/queries",
    tags=["Public Catalog"],
    response_class=Response,
    summary="Run predefined XPath queries (XML)",
    description=f"{_XML_CONTRACT_NOTE}\n\nReturns `<queries>` with one `<query>` per named XPath and `<results>` snippets.",
    responses={
        200: _xml_response("XML document root `<queries>`", _XML_QUERIES_200_EXAMPLE),
        400: _XML_RESPONSES[400],
        500: _XML_RESPONSES[500],
    },
)
def get_queries(request: Request) -> Response:
    try:
        _assert_xml_headers(request)
        payload = run_named_queries()
        return Response(content=payload, media_type="application/xml")
    except AppError as exc:
        return Response(content=xml_error_response(exc.code, exc.message), status_code=exc.status_code, media_type="application/xml")
