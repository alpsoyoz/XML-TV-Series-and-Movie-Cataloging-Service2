from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import xmlschema
from lxml import etree
from utils.queries import NAMED_QUERIES

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = BASE_DIR / "data" / "catalog.xml"
XSD_PATH = BASE_DIR / "schemas" / "schema.xsd"
XSLT_PATH = BASE_DIR / "data" / "style.xslt"


@dataclass
class AppError(Exception):
    status_code: int
    code: str
    message: str


def xml_error_response(code: str, message: str) -> bytes:
    root = etree.Element("error")
    etree.SubElement(root, "code").text = code
    etree.SubElement(root, "message").text = message
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8")


def _parse_xml_file(path: Path) -> etree._ElementTree:
    try:
        parser = etree.XMLParser(remove_blank_text=True)
        return etree.parse(str(path), parser)
    except OSError as exc:
        raise AppError(500, "file_error", f"Cannot read XML file: {exc}") from exc
    except etree.XMLSyntaxError as exc:
        raise AppError(500, "malformed_xml", f"XML syntax error in file: {exc}") from exc


def _get_schema() -> xmlschema.XMLSchema:
    try:
        return xmlschema.XMLSchema(str(XSD_PATH))
    except Exception as exc:
        raise AppError(500, "schema_error", f"Cannot load XSD schema: {exc}") from exc


def validate_catalog() -> None:
    schema = _get_schema()
    if not schema.is_valid(str(CATALOG_PATH)):
        errors = list(schema.iter_errors(str(CATALOG_PATH)))
        detail = errors[0].reason if errors else "Catalog does not satisfy schema."
        raise AppError(500, "schema_validation_failed", detail)


def get_catalog_tree() -> etree._ElementTree:
    tree = _parse_xml_file(CATALOG_PATH)
    validate_catalog()
    return tree


def list_items(
    min_rating: Optional[float] = None,
    genre: Optional[str] = None,
    language: Optional[str] = None,
    country: Optional[str] = None,
    year: Optional[int] = None,
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    kind: Optional[str] = None,
    sort_field: Optional[str] = None,
    sort_order: Optional[str] = None,
) -> bytes:
    tree = get_catalog_tree()
    root = tree.getroot()
    result = etree.Element("items")
    movie_nodes = list(root.xpath("./movies/movie"))
    show_nodes = list(root.xpath("./series/tvShow"))
    selected_kind = (kind or "all").lower()
    if selected_kind not in {"all", "movie", "tvshow"}:
        raise AppError(400, "invalid_query_param", "kind must be one of: all, movie, tvShow.")
    if selected_kind == "movie":
        combined = movie_nodes
    elif selected_kind == "tvshow":
        combined = show_nodes
    else:
        combined = movie_nodes + show_nodes

    if genre is not None and genre not in {"Thriller", "Mystery", "Drama", "Action"}:
        raise AppError(400, "invalid_query_param", "genre must be one of: Thriller, Mystery, Drama, Action.")
    if sort_field is not None and sort_field not in {"imdbRating", "releaseYear", "title"}:
        raise AppError(400, "invalid_query_param", "sort must be one of: imdbRating, releaseYear, title.")
    if sort_order is not None and sort_order not in {"asc", "desc"}:
        raise AppError(400, "invalid_query_param", "order must be one of: asc, desc.")

    filtered_nodes: list[etree._Element] = []
    for node in combined:
        rating = float(node.findtext("imdbRating", "0"))
        if min_rating is not None and rating < min_rating:
            continue
        if genre is not None and node.findtext("genre", "") != genre:
            continue
        if language is not None and node.findtext("originalLanguage", "").lower() != language.lower():
            continue
        if country is not None:
            if node.tag != "movie":
                continue
            if node.findtext("country", "").lower() != country.lower():
                continue
        release_year = int(node.findtext("releaseYear", "0"))
        if year is not None and release_year != year:
            continue
        if min_year is not None and release_year < min_year:
            continue
        if max_year is not None and release_year > max_year:
            continue
        filtered_nodes.append(node)

    if sort_field is not None:
        reverse = (sort_order or "desc") == "desc"
        if sort_field in {"imdbRating", "releaseYear"}:
            filtered_nodes.sort(key=lambda n: float(n.findtext(sort_field, "0")), reverse=reverse)
        else:
            filtered_nodes.sort(key=lambda n: n.findtext("title", "").lower(), reverse=reverse)

    for node in filtered_nodes:
        result.append(node)
    return etree.tostring(result, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def get_item_by_id(item_id: str) -> bytes:
    tree = get_catalog_tree()
    root = tree.getroot()
    nodes = root.xpath(f"./movies/movie[@id='{item_id}'] | ./series/tvShow[@id='{item_id}']")
    if not nodes:
        raise AppError(404, "not_found", f"Item '{item_id}' was not found.")
    out = etree.Element("item")
    out.append(nodes[0])
    return etree.tostring(out, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def _validate_incoming_item(item_element: etree._Element) -> None:
    schema = _get_schema()
    wrapped_root = etree.Element("videoCatalog")
    movies = etree.SubElement(wrapped_root, "movies")
    series = etree.SubElement(wrapped_root, "series")
    if item_element.tag == "movie":
        movies.append(item_element)
        placeholder = etree.SubElement(series, "tvShow", id="ser-placeholder")
        etree.SubElement(placeholder, "title").text = "Placeholder"
        etree.SubElement(placeholder, "originalLanguage").text = "English"
        etree.SubElement(placeholder, "genre").text = "Drama"
        etree.SubElement(placeholder, "releaseYear").text = "2010"
        etree.SubElement(placeholder, "imdbRating").text = "7.0"
        etree.SubElement(placeholder, "country").text = "USA"
        etree.SubElement(placeholder, "synopsis").text = "Placeholder"
        cast = etree.SubElement(placeholder, "cast")
        actor = etree.SubElement(cast, "actor", id="actor-pl-1")
        etree.SubElement(actor, "name").text = "Placeholder"
        etree.SubElement(actor, "role").text = "Main"
        seasons = etree.SubElement(placeholder, "seasons")
        season = etree.SubElement(seasons, "season", number="1")
        episodes = etree.SubElement(season, "episodes")
        episode = etree.SubElement(episodes, "episode", id="ep-pl-1")
        etree.SubElement(episode, "title").text = "Episode"
        etree.SubElement(episode, "durationMinutes").text = "45"
    elif item_element.tag == "tvShow":
        series.append(item_element)
        placeholder = etree.SubElement(movies, "movie", id="mov-placeholder")
        etree.SubElement(placeholder, "title").text = "Placeholder"
        etree.SubElement(placeholder, "originalLanguage").text = "English"
        etree.SubElement(placeholder, "genre").text = "Drama"
        etree.SubElement(placeholder, "releaseYear").text = "2010"
        etree.SubElement(placeholder, "imdbRating").text = "7.0"
        etree.SubElement(placeholder, "country").text = "USA"
        etree.SubElement(placeholder, "synopsis").text = "Placeholder"
        cast = etree.SubElement(placeholder, "cast")
        actor = etree.SubElement(cast, "actor", id="actor-pl-2")
        etree.SubElement(actor, "name").text = "Placeholder"
        etree.SubElement(actor, "role").text = "Lead"
    else:
        raise AppError(400, "invalid_item", "Root element must be <movie> or <tvShow>.")
    xml_bytes = etree.tostring(wrapped_root, xml_declaration=True, encoding="UTF-8")
    if not schema.is_valid(xml_bytes):
        errors = list(schema.iter_errors(xml_bytes))
        reason = errors[0].reason if errors else "Incoming item is not XSD-compliant."
        raise AppError(400, "schema_validation_failed", reason)


def append_item(xml_payload: bytes) -> bytes:
    try:
        item_element = etree.fromstring(xml_payload)
    except etree.XMLSyntaxError as exc:
        raise AppError(400, "malformed_xml", f"Malformed XML payload: {exc}") from exc
    _validate_incoming_item(item_element)
    tree = _parse_xml_file(CATALOG_PATH)
    root = tree.getroot()
    item_id = item_element.get("id")
    if not item_id:
        raise AppError(400, "missing_required_field", "Incoming item must include id attribute.")
    duplicate = root.xpath(f"./movies/movie[@id='{item_id}'] | ./series/tvShow[@id='{item_id}']")
    if duplicate:
        raise AppError(400, "duplicate_id", f"ID '{item_id}' already exists.")
    if item_element.tag == "movie":
        root.find("movies").append(item_element)
    else:
        root.find("series").append(item_element)
    validate_catalog_tree(root)
    tree.write(str(CATALOG_PATH), pretty_print=True, xml_declaration=True, encoding="UTF-8")
    out = etree.Element("created")
    out.append(item_element)
    return etree.tostring(out, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def delete_item(item_id: str) -> bytes:
    tree = _parse_xml_file(CATALOG_PATH)
    root = tree.getroot()
    nodes = root.xpath(f"./movies/movie[@id='{item_id}'] | ./series/tvShow[@id='{item_id}']")
    if not nodes:
        raise AppError(404, "not_found", f"Item '{item_id}' was not found.")
    node = nodes[0]
    parent = node.getparent()
    parent.remove(node)
    validate_catalog_tree(root)
    tree.write(str(CATALOG_PATH), pretty_print=True, xml_declaration=True, encoding="UTF-8")
    out = etree.Element("deleted")
    etree.SubElement(out, "id").text = item_id
    return etree.tostring(out, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def validate_catalog_tree(root: etree._Element) -> None:
    schema = _get_schema()
    xml_bytes = etree.tostring(root, xml_declaration=True, encoding="UTF-8")
    if not schema.is_valid(xml_bytes):
        errors = list(schema.iter_errors(xml_bytes))
        reason = errors[0].reason if errors else "Tree does not satisfy schema."
        raise AppError(400, "schema_validation_failed", reason)


def apply_xslt_report() -> bytes:
    tree = get_catalog_tree()
    try:
        xslt_tree = _parse_xml_file(XSLT_PATH)
        transform = etree.XSLT(xslt_tree)
        html_tree = transform(tree)
    except etree.XSLTError as exc:
        raise AppError(500, "xslt_error", f"Cannot apply XSLT transformation: {exc}") from exc
    return bytes(html_tree)


def import_external_movie(json_obj: dict) -> bytes:
    movie = etree.Element("movie", id=f"mov-ext-{json_obj.get('id', '0000')}")
    etree.SubElement(movie, "title").text = str(json_obj.get("title", "External Item")).title()[:80]
    etree.SubElement(movie, "originalLanguage").text = "English"
    etree.SubElement(movie, "genre").text = "Drama"
    etree.SubElement(movie, "releaseYear").text = "2021"
    etree.SubElement(movie, "imdbRating").text = "7.5"
    etree.SubElement(movie, "country").text = "USA"
    etree.SubElement(movie, "synopsis").text = str(json_obj.get("body", "Imported from external JSON API."))[:220]
    cast = etree.SubElement(movie, "cast")
    actor = etree.SubElement(cast, "actor", id=f"actor-ext-{json_obj.get('id', '1')}")
    etree.SubElement(actor, "name").text = "External Actor"
    etree.SubElement(actor, "role").text = "Lead"
    payload = etree.tostring(movie, xml_declaration=True, encoding="UTF-8")
    return append_item(payload)


def update_item(item_id: str, xml_payload: bytes) -> bytes:
    try:
        patch_element = etree.fromstring(xml_payload)
    except etree.XMLSyntaxError as exc:
        raise AppError(400, "malformed_xml", f"Malformed XML payload: {exc}") from exc
    if patch_element.tag != "patch":
        raise AppError(400, "invalid_patch", "Root element must be <patch>.")
    if len(patch_element) == 0:
        raise AppError(400, "empty_patch", "Patch payload must include at least one field.")

    allowed_fields = {"title", "originalLanguage", "genre", "releaseYear", "imdbRating", "country", "synopsis"}
    tree = _parse_xml_file(CATALOG_PATH)
    root = tree.getroot()
    nodes = root.xpath(f"./movies/movie[@id='{item_id}'] | ./series/tvShow[@id='{item_id}']")
    if not nodes:
        raise AppError(404, "not_found", f"Item '{item_id}' was not found.")
    target = nodes[0]

    for child in patch_element:
        if child.tag not in allowed_fields:
            raise AppError(400, "invalid_patch_field", f"Field '{child.tag}' is not patchable.")
        target_child = target.find(child.tag)
        if target_child is None:
            raise AppError(400, "invalid_patch_field", f"Field '{child.tag}' does not exist on this item.")
        target_child.text = child.text

    validate_catalog_tree(root)
    tree.write(str(CATALOG_PATH), pretty_print=True, xml_declaration=True, encoding="UTF-8")
    out = etree.Element("updated")
    out.append(target)
    return etree.tostring(out, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def run_named_queries() -> bytes:
    tree = get_catalog_tree()
    root = tree.getroot()
    out = etree.Element("queries")

    max_rating = max(
        float(node.findtext("imdbRating", "0"))
        for node in root.xpath("./movies/movie | ./series/tvShow")
    )

    for name, xpath_expr in NAMED_QUERIES.items():
        resolved_xpath = xpath_expr
        if "{max_rating}" in resolved_xpath:
            resolved_xpath = resolved_xpath.format(max_rating=max_rating)
        nodes = root.xpath(resolved_xpath)

        q = etree.SubElement(out, "query", name=name)
        etree.SubElement(q, "xpath").text = resolved_xpath
        results = etree.SubElement(q, "results", count=str(len(nodes)))
        for node in nodes:
            entry = etree.SubElement(results, "item", id=node.get("id", ""), kind=node.tag)
            etree.SubElement(entry, "title").text = node.findtext("title", "")
            etree.SubElement(entry, "imdbRating").text = node.findtext("imdbRating", "")

    return etree.tostring(out, xml_declaration=True, encoding="UTF-8", pretty_print=True)
