#!/usr/bin/env python3
"""Static contract tests for the independent Sermons search and browse UI."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
site = root / "site"
sermons = site / "sermons"
catalogue = json.loads((sermons / "catalogue.json").read_text(encoding="utf-8"))
entries = catalogue["entries"]
available = [entry for entry in entries if entry["status"] == "available"]
missing = [entry for entry in entries if entry["status"] != "available"]

assert len(entries) >= 190, "The Madan index unexpectedly lost entries"
assert len(available) >= 100, "Too few available sermons to build a useful full-text index"
assert len(available) + len(missing) == len(entries)

main = (sermons / "index.html").read_text(encoding="utf-8")
js = (sermons / "listing.js").read_text(encoding="utf-8")
assert 'id="q"' in main and 'Search the full text of the sermons' in main
assert 'id="search-hits"' in main and 'id="sermon-browse"' in main
assert 'id="browse-q"' not in main, "Remove the redundant catalogue query box"
assert 'id="sort"' in main and 'Chronological / date range' in main
assert 'Title A–Z' in main and 'Scripture (Madan order)' in main
assert 'id="scope"' not in main and "querySelector('#scope')" not in js
assert "querySelector('#sort')" in js and 'browseQ' not in js
assert "let items=[...data]" in js, "Browse must retain all catalogue entries"
assert 'href="missing.html"' in main, "Retain access to the unresolved-sermon list"
assert 'type="module" src="listing-dates3.js"' in main
assert (sermons / "listing-dates3.js").read_text(encoding="utf-8") == js
assert 'id="year-from" type="number" min="1" max="9999" step="1" value="1828"' in main
assert 'id="year-to" type="number" min="1" max="9999" step="1" value="1882"' in main
assert "yearFrom.addEventListener('input',scheduleSearch)" in js
assert "yearTo.addEventListener('input',scheduleSearch)" in js
assert "sermon_id:{any:eligible}" in js
assert "dateMatches(e.date_info,from,to)" in js
assert "if(lo==null&&hi==null)return true;" in js, "Undated sermons must always remain searchable"
# The catalogue must be visible before any JavaScript runs.
preloaded = main.split('<ol id="list" style="padding-left:0">', 1)[1].split('</ol>', 1)[0]
assert preloaded.count('<li ') == len(entries), "Preload every catalogue entry in HTML"
assert f'{len(entries)} sermons shown' in main
assert re.findall(r'href="(m\d{3}\.html)"', preloaded) == [
    e["id"] + ".html" for e in sorted(entries, key=lambda e: e["order"]) if e["status"] == "available"
], "Static catalogue links must include all readable sermons in Madan order"
assert preloaded.count('Text not yet located') == len(missing)
assert "import('./pagefind/pagefind.js')" in js, "Sermon search must use its own Pagefind index"
assert "searchWithOcrVariants(p,query,options)" in js, "Search sermon text, including bounded OCR variants"
assert "from '../ocr_variants.js'" in js, "Use shared OCR search helper"
assert "function hitSentence(d,query)" in js, "Compute contextual sermon sentences"
assert "d.locations" in js, "Use Pagefind's actual match location in the OCR"
assert "hitSentence(d,q.value.trim())" in js, "Display the highlighted sentence below each result"
assert "sermonResultUrl(d.url)" in js, "Resolve sermon links against their canonical location"
assert "<mark>" in js and "d.excerpt" in js, "Highlight terms and retain Pagefind fallback"
assert "const initial=new URLSearchParams" in js, "Search links must be shareable"
assert "browse.hidden=!!query" in js and "searchArea.hidden=!query" in js
assert 'id="search-more"' in main and "batch=all.slice(shown,shown+20)" in js

sample = [available[0], available[len(available)//2], available[-1]]
for sermon in sample:
    page = (sermons / (sermon["id"] + ".html")).read_text(encoding="utf-8")
    assert '<article id="sermon-text" class="ocr" data-pagefind-body' in page
    assert '<meta data-pagefind-meta="sermon_title[content]"' in page
    assert '<meta data-pagefind-meta="scripture[content]"' in page
    assert '<meta data-pagefind-meta="sermon_date[content]"' in page
    assert f'<meta data-pagefind-filter="sermon_id[content]" content="{sermon["id"]}">' in page
    assert '<meta data-pagefind-meta="source[content]"' in page
    assert 'src="../reader.js" defer' in page, "Search result should highlight its terms"
    assert "src=\"within.js\" defer" in page, "Maintain per-sermon find"
    assert len(re.findall(r"\w+", page)) > 1000, "Extracted sermon seems too short"

# Owner-approved University Sermons I and II, including genuine prefatory matter.
requested = {
    "m065": "PREFACE", "m110": "PREFACE", "m144": "SERMON",
    "m142": "PREFACE", "m177": "justification",
    "m166": "ADVERTISEMENT", "m137": "ALL", "m107": "SEEMON",
    "m119": "SERMON", "m136": "SEEMON", "m105": "SEEMO",
    "m036": "SERMON", "m028": "SERMOX", "m030": "seemo", "m148": "SEEMON",
}
by_id = {e["id"]: e for e in entries}
for sid, anchor in requested.items():
    e = by_id[sid]
    assert e["status"] == "available", (sid, e.get("reason"))
    assert e["method"] == "Owner-reviewed pamphlet or numbered-sermon OCR boundaries"
    assert e["end"] - e["start"] >= 15_000, (sid, e.get("characters"))
    html_path = sermons / (sid + ".html")
    page_text = html_path.read_text(encoding="utf-8")
    assert anchor.lower() in page_text.lower(), (sid, anchor)
# Correct an existing table-of-contents-only error for Real Faith Entire.
assert by_id["m118"]["status"] == "available"
assert by_id["m118"]["start"] > by_id["m137"]["end"] - 5
assert by_id["m002"]["status"] == "available"
assert by_id["m021"]["status"] == "available", "Volume II almsgiving boundary should now be safe"
# Each real sermon must have no overlap with any other owner-approved segment.
reviewed = sorted((e for e in entries if e.get("method") == "Owner-reviewed pamphlet or numbered-sermon OCR boundaries"), key=lambda e: (e["code"], e["start"]))
for earlier, later in zip(reviewed, reviewed[1:]):
    if earlier["code"] == later["code"]:
        assert earlier["end"] <= later["start"], (earlier["id"], later["id"])

generated = sorted(p.name for p in sermons.glob("m???.html"))
expected = sorted(e["id"] + ".html" for e in available)
assert generated == expected, "Sermon HTML should exist for all and only available sermons"
print(f"SERMON SEARCH TEST: {len(available)} individually searchable sermons; "
      f"{len(missing)} unresolved entries remain browsable; independent search UI OK")
