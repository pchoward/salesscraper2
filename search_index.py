"""Every sport's searchable deals, for searching across sports (owner,
2026-12-05: "the search should be super robust ... typing something will
give results if it exists on the site").

Search runs in each sport's page with the shared engine (search/search.js,
``SkateSearch``), which indexes the deal rows' data attributes
(``docFromRow``) plus each deal's filter values as words
(``technicalSearchWords`` in page.js). This reads the same things from each
built sport page and writes them as ``navigation/search-<sport>.json``:
``{"aliases": the sport's search words, "rows": [...]}``, each row a plain
object with the same keys as a row's ``dataset``, so another
sport's page can index them with ``SkateSearch.docFromRow`` and match them
with the same synonyms, store names, typed sizes and spec words as its own
deals. Prices and per-variant offers are left out (they're what makes the
pages big, and a count of matches doesn't need them).

Written by ``previews.publish`` next to the category files; deterministic
for the same pages.
"""

import hashlib
import json
import os
import re
from html.parser import HTMLParser

# The row fields SkateSearch.docFromRow and rowAllows read, minus offers, plus
# what the page's typed filters check (price, discount: "under $100",
# "40% off"). A truck's native sizes ("independent:159") stand in for its
# offers, for "indy 159".
FIELDS = ("id", "name", "brand", "part", "store", "shape", "duros", "size", "diameters", "widths",
          "price", "original", "discount", "score")  # score: the deal score, for ranking previews


def _camel(attribute):
    return re.sub(r"-([a-z])", lambda match: match.group(1).upper(), attribute)


class _Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.urls = [], []
        self._catalog, self._chunks = False, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("id") == "technicalCatalog":
            self._catalog = True
        if "deal-row" not in (attrs.get("class") or "").split():
            return
        row = {}
        for name, value in attrs.items():
            if name.startswith("data-") and value:
                key = _camel(name[5:])
                if key in FIELDS:
                    row[key] = value
        natives = _truck_natives(attrs.get("data-truck-offers"))
        if natives:
            row["truckNatives"] = natives
        if row.get("id") and row.get("name"):
            self.rows.append(row)
            self.urls.append(attrs.get("data-url") or "")

    def handle_data(self, data):
        if self._catalog:
            self._chunks.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self._catalog = False


def _truck_natives(text):
    """ "ace:60 ace:66" from a row's truck offers (truck_fit.offers_for keys)."""
    try:
        offers = json.loads(text or "[]")
    except ValueError:
        return ""
    keys = []
    for offer in offers if isinstance(offers, list) else []:
        key = (offer or {}).get("key") if isinstance(offer, dict) else None
        if key and key not in keys:
            keys.append(key)
    return " ".join(keys)


def _spec_values(catalog_text):
    """{url: "ski_length=180–189 cm|ski_gender=Men"}: each deal's filter values by
    URL parameter, for typed specs in another sport (spec_fields)."""
    try:
        catalog = json.loads(catalog_text)
    except ValueError:
        return {}
    params = {field.get("key"): field.get("param") for field in (catalog or {}).get("fields") or []}
    out = {}
    for url, item in ((catalog or {}).get("items") or {}).items():
        seen = []
        for offer in (item or {}).get("offers") or []:
            for key, values in ((offer or {}).get("specs") or {}).items():
                param = params.get(key)
                for value in (values if isinstance(values, list) else [values]) if param else []:
                    pair = f"{param}={value}"
                    if value not in (None, "") and pair not in seen:
                        seen.append(pair)
        if seen:
            out[url] = "|".join(seen)
    return out


def _spec_words(catalog_text):
    """{url: "Knees Full face Youth ..."}: page.js technicalSearchWords, in Python."""
    try:
        catalog = json.loads(catalog_text)
    except ValueError:
        return {}
    out = {}
    for url, item in ((catalog or {}).get("items") or {}).items():
        seen = []
        for offer in (item or {}).get("offers") or []:
            for values in ((offer or {}).get("specs") or {}).values():
                for value in values if isinstance(values, list) else [values]:
                    text = " ".join(re.sub(r"\([^)]*\)", " ", str("" if value is None else value)).split())
                    if text and text not in seen:
                        seen.append(text)
        if seen:
            out[url] = " ".join(seen)
    return out


# Typed specs (owner, 2026-12-05: "180 skis", "medium helmet", "size 10
# boots"): each filter's words, values and the numbers in them, so the search
# engine can turn typed sizes into the same filter as ticking its box.
_DASH = "[-\u2013\u2014]"
_NUM = r"(\d+(?:\.\d+)?)"
_UNIT = r"\s*(cm|mm|in|\"|m|t|h|l)?\b"
SIZE_WORDS = {
    "XXS": ["xxs", "2xs"], "XS": ["xs", "x-small", "extra small"], "S": ["s", "small", "sm"],
    "M": ["m", "medium", "med", "md"], "L": ["l", "large", "lg"], "XL": ["xl", "x-large", "extra large"],
    "XXL": ["xxl", "2xl", "xx-large"], "XXXL": ["xxxl", "3xl"], "S/M": ["s/m", "small/medium"],
    "M/L": ["m/l", "medium/large"], "L/XL": ["l/xl", "large/x-large"], "One size": ["one size", "os"],
}
# Words people type for a field that its label doesn't say.
FIELD_WORDS = {
    "mondo": ["mondo", "boot size", "size"], "boot_size": ["boot size", "size", "us"], "board_size": ["size", "cm"],
    "length": ["length", "long", "cm"], "waist": ["waist", "underfoot", "mm"], "flex": ["flex"],
    "radius": ["radius", "turn radius"], "din": ["din"], "brake": ["brake"], "last": ["last"],
    "prot_size": ["size"], "frame_size": ["frame size", "size", "frame"], "binding_size": ["size"],
    "apparel_size": ["size"], "goggle_size": ["size", "frame"], "wheel_size": ["wheel", "wheels", "inch", "in"],
    "tire_width": ["width", "tire", "tires"], "travel_mm": ["travel", "mm"], "rotor_mm": ["rotor", "rotors", "mm"],
    "speed": ["speed", "spd"], "teeth": ["teeth", "tooth", "t"], "hub_holes": ["holes", "hole", "h"],
    "top_tube": ["top tube", "toptube", "tt"], "pack_volume": ["liters", "liter", "l"],
}


def _number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def value_range(value):
    """{min, max, unit} the numbers in a filter value state, or {}."""
    text = str(value or "").strip()
    found = {}
    match = re.search(_NUM + r"\s*" + _DASH + r"\s*" + _NUM + _UNIT, text, re.I)
    if match:
        found = {"min": _number(match.group(1)), "max": _number(match.group(2)), "unit": match.group(3)}
    elif re.search(r"(?i)\b(?:under|up to|below)\s+" + _NUM + _UNIT, text):
        match = re.search(r"(?i)\b(under|up to|below)\s+" + _NUM + _UNIT, text)
        top = _number(match.group(2))
        found = {"max": top if match.group(1).lower() == "up to" else top - 0.01, "unit": match.group(3)}
    elif re.search(_NUM + _UNIT + r"\s*(?:and (?:up|over|wider|longer)|\+)", text, re.I):
        match = re.search(_NUM + _UNIT + r"\s*(?:and (?:up|over|wider|longer)|\+)", text, re.I)
        found = {"min": _number(match.group(1)), "unit": match.group(2)}
    elif re.search(r"(?i)\b(?:over|wider than|more than)\s+" + _NUM + _UNIT, text):
        match = re.search(r"(?i)\b(?:over|wider than|more than)\s+" + _NUM + _UNIT, text)
        found = {"min": _number(match.group(1)) + 0.01, "unit": match.group(2)}
    else:
        match = re.fullmatch(r"\s*" + _NUM + r"\s*(cm|mm|in|\"|t|h|l|-speed)?\s*", text, re.I)
        if match:
            number = _number(match.group(1))
            found = {"min": number, "max": number, "unit": (match.group(2) or "").replace("-speed", "speed") or None}
    if found.get("unit"):
        found["unit"] = "in" if found["unit"] == '"' else found["unit"].lower()
    return {key: value for key, value in found.items() if value is not None}


def spec_fields(catalog_text):
    """[{key, param, label, words, categories, values: [{value, min, max, unit, words}]}]
    from a page's technicalCatalog."""
    try:
        catalog = json.loads(catalog_text)
    except ValueError:
        return []
    fields = []
    for field in (catalog or {}).get("fields") or []:
        key, values = field.get("key"), field.get("values") or field.get("order") or []
        if not key or not values:
            continue
        label = re.sub(r"\([^)]*\)", " ", str(field.get("label") or "")).lower()
        words = [" ".join(label.split())] + FIELD_WORDS.get(key, [])
        entries = []
        for value in values:
            entry = {"value": value}
            entry.update(value_range(value))
            if str(value) in SIZE_WORDS:
                entry["words"] = SIZE_WORDS[str(value)]
            entries.append(entry)
        fields.append({"key": key, "param": field.get("param"), "label": field.get("label"),
                       "words": [w for w in dict.fromkeys(words) if w], "categories": field.get("categories") or [],
                       "values": entries})
    return fields


def rows_of(page_path):
    """The searchable rows of one built sport page."""
    parser = _Rows()
    # Fed whole: fed in pieces, the parser never passed on the spec catalog's
    # text (2026-12-05: no deal got its spec words, so "158 snowboard" found nothing).
    with open(page_path, encoding="utf-8") as handle:
        parser.feed(handle.read())
    parser.close()
    text = "".join(parser._chunks)
    specs = _spec_words(text) if text else {}
    values = _spec_values(text) if text else {}
    rows = []
    for row, url in zip(parser.rows, parser.urls):
        row = dict(row)
        if specs.get(url):
            row["specs"] = specs[url]
        if values.get(url):
            row["values"] = values[url]
        rows.append(row)
    return rows


def vocabulary(sport_id):
    """The sport's own search words (sports/<id>/aliases.json, Skate's is
    search/aliases.json): the page configures SkateSearch with them, so
    another sport's deals must be matched with theirs ("tld" is Troy Lee
    Designs on MTB)."""
    import sports
    sport = sports.SPORTS.get(sport_id)
    path = sport.aliases_file() if sport else None
    try:
        with open(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "search", "aliases.json"),
                  encoding="utf-8") as handle:
            aliases = json.load(handle)
    except (OSError, ValueError, TypeError):
        return {}
    from sports.headings import search_vocabulary
    return search_vocabulary(sport_id, aliases)  # as the page configures it


def fields_of(page_path):
    """The typed-spec fields of one built sport page (see spec_fields)."""
    with open(page_path, encoding="utf-8") as handle:
        text = handle.read()
    match = re.search(r'<script type="application/json" id="technicalCatalog">(.*?)</script>', text, re.S)
    return spec_fields(match.group(1)) if match else []


_CARD = re.compile(r'<article class="deal-card"[^>]*?\bdata-id="(\d+)"[^>]*?\bdata-url="([^"]*)"(.*?)</article>', re.S)
_HERO = re.compile(r'<img class="hero" src="([^"]+)"')


def cards_of(page_path):
    """{row id: [store link, photo]} from a built page's card template, for the
    search preview (owner, 2026-12-05: option A, a separate file fetched only
    when a preview shows; the search file stays light)."""
    import html as html_lib
    with open(page_path, encoding="utf-8") as handle:
        text = handle.read()
    start = text.find('id="cardPool"')
    pool = text[start:text.find("</script>", start)] if start >= 0 else ""
    cards = {}
    for match in _CARD.finditer(pool):
        photo = _HERO.search(match.group(3))
        cards[match.group(1)] = [html_lib.unescape(match.group(2)), html_lib.unescape(photo.group(1)) if photo else ""]
    return cards


def publish_cards(output, pages):
    """Write navigation/cards-<sport>.json for each {sport id: page path};
    returns {sport id: versioned URL}."""
    urls = {}
    for sport_id, page in pages.items():
        if not page or not os.path.isfile(page):
            continue
        payload = json.dumps(cards_of(page), ensure_ascii=False, separators=(",", ":")) + "\n"
        relative = f"navigation/cards-{sport_id}.json"
        target = os.path.join(str(output), relative)
        if os.path.islink(target):
            raise ValueError("Public assets must not be symlinks")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(payload)
        urls[sport_id] = relative + "?v=" + hashlib.sha256(payload.encode()).hexdigest()[:12]
    return urls


def publish(output, pages):
    """Write navigation/search-<sport>.json ({"aliases", "rows"}) for each
    {sport id: page path}; returns {sport id: versioned URL}."""
    urls = {}
    for sport_id, page in pages.items():
        if not page or not os.path.isfile(page):
            continue
        payload = json.dumps({"aliases": vocabulary(sport_id), "fields": fields_of(page), "rows": rows_of(page)},
                             ensure_ascii=False, separators=(",", ":")) + "\n"
        relative = f"navigation/search-{sport_id}.json"
        target = os.path.join(str(output), relative)
        if os.path.islink(target):
            raise ValueError("Public assets must not be symlinks")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(payload)
        urls[sport_id] = relative + "?v=" + hashlib.sha256(payload.encode()).hexdigest()[:12]
    return urls
