from pathlib import Path

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse

from api.routes import router

_DESCRIPTION = """
## XML Movie & Series Cataloging API

A fully **XML-native** REST API built for the *155-8056 XML and Web Services* final project.

### What this API demonstrates
- XML dataset design with nested structure and consistent `camelCase` tags
- **XSD validation** (schema-level constraints: enums, ranges, types)
- **XPath** queries and **XSLT** transformation to HTML dashboard
- XML parsing and processing in Python (`lxml`, `xmlschema`)
- REST endpoints that accept and return **only** `application/xml`
- External JSON API consumption with conversion and re-validation into XML

### Request contract (all endpoints)
| Header | Required value |
|---|---|
| `Accept` | `application/xml` |
| `Content-Type` | `application/xml` *(POST only)* |

### Swagger UI notes
- In `/docs`, choose **`application/xml`** as the response media type before **Execute** so the generated request sends `Accept: application/xml`.
- If Swagger sends `Accept: application/json`, the API correctly returns **`400`** with `<error><code>invalid_accept_header</code></error>` — this demonstrates XML-only enforcement.
- For **`POST /api/v1/items`** and **`PATCH /api/v1/items/{item_id}`**, set request body media type to **`application/xml`** and paste the XML example.
- **`GET /api/v1/report`** success response is **`text/html`** only; errors are still **`application/xml`**.

### Quick links
| Link | Purpose |
|---|---|
| [/api/v1/report](/api/v1/report) | XSLT dashboard – rendered HTML catalog |
| [/readme](/readme) | Project README |
"""

_OPENAPI_TAGS = [
    {"name": "Public Catalog", "description": "Read-only catalog operations that return XML payloads."},
    {"name": "Admin Operations", "description": "Create, update (PATCH), and delete operations. Requests and responses use `application/xml`."},
    {"name": "External Integration", "description": "Imports external service data and converts it into XML."},
    {"name": "Reporting", "description": "XSLT-based HTML reporting endpoint (`text/html`)."},
]

app = FastAPI(
    title="XML Movie & Series Cataloging API",
    description=_DESCRIPTION,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=_OPENAPI_TAGS,
)


def custom_openapi() -> dict:
    """Post-process OpenAPI so Swagger reflects XML-first contracts (no stray JSON / 422 noise)."""
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        tags=_OPENAPI_TAGS,
    )
    for _path, path_item in openapi_schema.get("paths", {}).items():
        if not _path.startswith("/api/v1"):
            continue
        for method in ("get", "post", "put", "patch", "delete", "options", "head"):
            operation = path_item.get(method)
            if not isinstance(operation, dict):
                continue
            responses = operation.get("responses")
            if isinstance(responses, dict) and "422" in responses:
                del responses["422"]
            for _code, resp in list(operation.get("responses", {}).items()):
                if not isinstance(resp, dict):
                    continue
                content = resp.get("content")
                if isinstance(content, dict) and "application/json" in content:
                    del content["application/json"]
            request_body = operation.get("requestBody")
            if isinstance(request_body, dict):
                rb_content = request_body.get("content")
                if isinstance(rb_content, dict) and "application/json" in rb_content:
                    del rb_content["application/json"]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi

app.include_router(router)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def landing_page() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>XML Catalog API</title>
  <style>
    *{box-sizing:border-box;margin:0;padding:0}
    body{font-family:'Segoe UI',sans-serif;background:#0d0d0d;color:#e8e8e8;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:100vh;padding:2rem}
    .badge{background:#c0392b;color:#fff;font-size:.7rem;padding:2px 8px;border-radius:12px;text-transform:uppercase;letter-spacing:.05em}
    h1{font-size:2.2rem;font-weight:700;margin-top:.6rem;text-align:center}
    p.sub{color:#888;margin:.6rem 0 2.5rem;text-align:center;max-width:520px;line-height:1.6}
    .cards{display:flex;gap:1.2rem;flex-wrap:wrap;justify-content:center}
    .card{background:#1a1a1a;border:1px solid #2e2e2e;border-radius:12px;padding:1.8rem 2rem;width:220px;text-align:center;text-decoration:none;color:inherit;transition:border-color .2s,transform .2s}
    .card:hover{border-color:#c0392b;transform:translateY(-4px)}
    .card .icon{font-size:2rem;margin-bottom:.8rem}
    .card h3{font-size:1rem;font-weight:600;margin-bottom:.4rem}
    .card p{font-size:.8rem;color:#888;line-height:1.5}
    footer{margin-top:3rem;font-size:.75rem;color:#444}
  </style>
</head>
<body>
  <span class="badge">Final Project &mdash; XML &amp; Web Services</span>
  <h1>Movies &amp; TV Shows Archive</h1>
  <p class="sub">XML-native REST API — 40 real movies and 15 real TV shows with XSD validation, XPath queries, XSLT transformation and external JSON integration.</p>
  <div class="cards">
    <a class="card" href="/docs">
      <div class="icon">&#128196;</div>
      <h3>Interactive API Docs</h3>
      <p>Swagger UI &mdash; explore and test all endpoints</p>
    </a>
    <a class="card" href="/api/v1/report">
      <div class="icon">&#127916;</div>
      <h3>Movie Catalog Report</h3>
      <p>XSLT-generated HTML dashboard of the full catalog</p>
    </a>
    <a class="card" href="/readme">
      <div class="icon">&#128214;</div>
      <h3>Project README</h3>
      <p>Setup instructions, curl examples and data overview</p>
    </a>
  </div>
  <footer>155-8056 XML and Web Services &mdash; FastAPI + lxml + xmlschema</footer>
</body>
</html>"""


@app.get("/readme", response_class=HTMLResponse, include_in_schema=False)
def readme_page() -> str:
    readme_path = Path(__file__).resolve().parent / "README.md"
    content = readme_path.read_text(encoding="utf-8") if readme_path.exists() else "README.md not found."
    escaped = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>README - XML Catalog API</title>
  <style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:'Segoe UI',sans-serif;background:#0d0d0d;color:#e8e8e8;padding:2rem;max-width:860px;margin:0 auto}}
    a.back{{display:inline-block;margin-bottom:1.5rem;color:#c0392b;text-decoration:none;font-size:.9rem}}
    a.back:hover{{text-decoration:underline}}
    pre{{background:#1a1a1a;border:1px solid #2e2e2e;border-radius:8px;padding:1.5rem;white-space:pre-wrap;word-break:break-word;line-height:1.7;font-size:.875rem;color:#ccc}}
  </style>
</head>
<body>
  <a class="back" href="/">&larr; Back to Home</a>
  <pre>{escaped}</pre>
</body>
</html>"""
