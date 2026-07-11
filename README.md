# Movies & TV Shows Catalog API

A fully XML-native REST API built as a final project for the *155-8056 XML and Web Services* course. The project demonstrates XML dataset design, XSD validation, XPath queries, XSLT transformation, XML parsing in Python, and REST API integration with XML-only request/response contracts.

## Dataset

The catalog contains **40 real movies** and **15 real TV shows** drawn from well-known international productions across four genres (Thriller, Mystery, Drama, Action). Titles include entries such as *Se7en*, *The Godfather*, *Breaking Bad*, *Parasite*, *The Wire*, *Money Heist*, and *Sherlock*.

- IMDb ratings were recorded at dataset creation time and may differ from current values.
- TV shows use a minimal but schema-valid representation: one `<season>` node per real season, each containing one representative `<episode>` node.
- All metadata (title, year, country, language, cast) reflects publicly available information.

## Project Structure

```
data/
  catalog.xml          # Main XML dataset (40 movies + 15 TV shows)
  invalid_catalog.xml  # Intentionally invalid XML (XSD failure demo)
  style.xslt           # XSLT stylesheet producing the HTML dashboard
schemas/
  schema.xsd           # XSD schema for validating the catalog
utils/
  xml_handler.py       # XML parsing, validation, XPath, XSLT, CRUD logic
  queries.py           # Predefined XPath query constants
api/
  routes.py            # FastAPI router with XML-only endpoints
main.py                # Application entry point
requirements.txt       # Python dependencies
```

## Setup

1. Python 3.10 or higher is required.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the development server:
   ```bash
   py -m uvicorn main:app --reload --host 127.0.0.1 --port 9000
   ```
4. Open your browser and navigate to `http://127.0.0.1:9000`.

## API Base URL

```
http://127.0.0.1:9000/api/v1
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/v1/items` | List all catalog entries with optional server-side filtering and sorting |
| `GET` | `/api/v1/items/{id}` | Retrieve a single movie or TV show by ID |
| `POST` | `/api/v1/items` | Add a new movie or TV show to the catalog |
| `PATCH` | `/api/v1/items/{id}` | Partially update a movie or TV show (`title`, `language`, `genre`, year, rating, country, synopsis) |
| `DELETE` | `/api/v1/items/{id}` | Remove an entry from the catalog |
| `GET` | `/api/v1/queries` | Run predefined XPath query set and return XML results |
| `POST` | `/api/v1/external-import` | Fetch data from an external JSON API, convert to XML, and save |
| `GET` | `/api/v1/report` | XSLT-generated HTML dashboard with filtering and sorting |

## XML Header Contract

All API endpoints enforce strict XML content negotiation:

| Header | Required value |
|--------|----------------|
| `Accept` | `application/xml` |
| `Content-Type` | `application/xml` *(POST and PATCH requests with a body)* |

Requests that do not include the correct headers will receive a `400 Bad Request` response with an XML error body.

## Server-Side Filtering and Sorting (`GET /api/v1/items`)

All query parameters are optional. If none are provided, behavior stays exactly the same as before.

| Parameter | Type | Example | Notes |
|-----------|------|---------|-------|
| `minRating` | float | `8.0` | Minimum IMDb rating |
| `genre` | enum | `Thriller` | `Thriller`, `Mystery`, `Drama`, `Action` |
| `language` | string | `English` | Matches `originalLanguage` |
| `country` | string | `USA` | Applies to movie items |
| `year` | int | `2019` | Exact release year |
| `minYear` | int | `2010` | Lower year bound |
| `maxYear` | int | `2024` | Upper year bound |
| `kind` | enum | `movie` | `all`, `movie`, `tvShow` |
| `sort` | enum | `imdbRating` | `imdbRating`, `releaseYear`, `title` |
| `order` | enum | `desc` | `asc` or `desc` |

## Quick Links (when server is running)

| URL | Purpose |
|-----|---------|
| `http://127.0.0.1:9000/` | Landing page |
| `http://127.0.0.1:9000/docs` | Swagger UI — interactive API documentation |
| `http://127.0.0.1:9000/api/v1/report` | XSLT HTML dashboard with filter and sort controls |
| `http://127.0.0.1:9000/readme` | This README rendered as HTML |

## Swagger UI notes (`/docs`)

- OpenAPI is post-processed so `/api/v1/*` operations document **`application/xml`** responses (and **`text/html`** only for successful `GET /api/v1/report`). Misleading `application/json` entries and default **`422`** documentation are removed from those paths so the spec matches the course XML-first contract.
- Before clicking **Execute** on an XML endpoint, set the **Media type** dropdown to **`application/xml`** so Swagger sends `Accept: application/xml`. If it sends `Accept: application/json`, you will get **`400`** with `<code>invalid_accept_header</code>` — that is expected and shows enforcement of the XML contract.
- For **`POST /api/v1/items`** and **`PATCH /api/v1/items/{item_id}`**, choose **`application/xml`** for the request body and paste the XML example from the docs.
- **`GET /api/v1/report`**: success is **`text/html`**; error responses are still **`application/xml`**.
- For guaranteed behavior, use the **`curl.exe`** examples below (they always send the correct headers).

## Sample cURL Commands

**List all items:**
```bash
curl -X GET "http://127.0.0.1:9000/api/v1/items" -H "Accept: application/xml"
```

**Filter by minimum IMDb rating:**
```bash
curl -X GET "http://127.0.0.1:9000/api/v1/items?minRating=8.5" -H "Accept: application/xml"
```

**Filter + sort from API side:**
```bash
curl -X GET "http://127.0.0.1:9000/api/v1/items?kind=movie&genre=Thriller&minRating=8.0&sort=imdbRating&order=desc" -H "Accept: application/xml"
```

**Get a single movie:**
```bash
curl -X GET "http://127.0.0.1:9000/api/v1/items/mov-0001" -H "Accept: application/xml"
```

**Add a new movie (POST):**
```bash
curl.exe -X POST "http://127.0.0.1:9000/api/v1/items" -H "Content-Type: application/xml" -H "Accept: application/xml" --data-binary "<movie id='mov-demo-1001'><title>The Prestige</title><originalLanguage>English</originalLanguage><genre>Mystery</genre><releaseYear>2006</releaseYear><imdbRating>8.5</imdbRating><country>USA</country><synopsis>Two rival magicians push their obsession with illusion to dangerous limits in Victorian London. Their escalating feud reveals the human cost of ambition and the price of a perfect trick.</synopsis><cast><actor id='actor-demo-1001-1'><name>Christian Bale</name><role>Alfred Borden</role></actor><actor id='actor-demo-1001-2'><name>Hugh Jackman</name><role>Robert Angier</role></actor></cast></movie>"
```

**Delete an entry:**
```bash
curl -X DELETE "http://127.0.0.1:9000/api/v1/items/mov-demo-1001" -H "Accept: application/xml"
```

**Patch an existing entry:**
```bash
curl.exe -X PATCH "http://127.0.0.1:9000/api/v1/items/mov-0001" -H "Content-Type: application/xml" -H "Accept: application/xml" --data-binary "<patch><imdbRating>8.9</imdbRating><synopsis>Updated synopsis first sentence. Updated synopsis second sentence.</synopsis></patch>"
```

**Run all predefined XPath queries:**
```bash
curl -X GET "http://127.0.0.1:9000/api/v1/queries" -H "Accept: application/xml"
```

**Trigger external JSON import:**
```bash
curl -X POST "http://127.0.0.1:9000/api/v1/external-import" -H "Accept: application/xml"
```

## XSD Validation

The schema (`schemas/schema.xsd`) enforces:
- Genre must be one of: `Thriller`, `Mystery`, `Drama`, `Action`
- `releaseYear` must be an integer between 1900 and 2035
- `imdbRating` must be a decimal between 0.0 and 10.0
- All elements must appear in the correct order (camelCase naming)
- At least one actor per `cast`, at least one season per TV show, at least one episode per season

To see XSD validation failure in action, call:
```bash
curl -X GET "http://127.0.0.1:9000/api/v1/items" -H "Accept: application/xml"
```
after temporarily replacing `catalog.xml` with `invalid_catalog.xml` — the API will return a `500` XML error response describing the validation failure.

## XPath Queries

Five meaningful XPath queries are defined in `utils/queries.py`:
1. Movies in Spanish
2. Movies of genre Mystery or Thriller
3. TV shows with more than 2 seasons
4. Items with IMDb rating above 8.0
5. Movies released between 2010 and 2025

Additional query constants are included for higher coverage (country-based, actor-based, recent high-rated, and highest-rated item extraction). You can preview all query outputs from `GET /api/v1/queries`.

## DTD (Alternative Validation)

The project also includes `schemas/schema.dtd` as an alternative, conceptual validation artifact for coursework completeness. Runtime validation remains XSD-based (`schemas/schema.xsd`) because XSD provides stronger data typing and constraints used by the API logic.

## XML Security - Conceptual Notes

For this catalog project, XML digital signature is documented conceptually rather than implemented in runtime. In a production extension, each critical XML payload (or each `<movie>` / `<tvShow>` node) could be signed with W3C XML Signature (`<ds:Signature>`) to ensure integrity and source authenticity. Verification would occur before persistence so tampered content is rejected. Python integration could use `xmlsec` with certificate-based key management. Because this project focuses on XML processing, validation, and transformation workflows, signature/encryption is kept as an optional architecture note to avoid changing the existing API contract and demo simplicity.

## Automated Tests

Run the integration-style API tests:

```bash
py -m pytest -q
```

Test suite highlights:
- XML contract checks (`Accept` / `Content-Type`)
- create/read/update/delete flows
- XSD failure and malformed XML handling
- `/api/v1/queries` and `/api/v1/report` response validation
- temp-catalog isolation so the real `data/catalog.xml` is not mutated by tests

## Technologies Used

- **Python 3.10+**
- **FastAPI** — REST API framework
- **Uvicorn** — ASGI server
- **lxml** — XML parsing, XPath queries, XSLT transformation
- **xmlschema** — XSD schema validation
- **requests** — External HTTP integration
