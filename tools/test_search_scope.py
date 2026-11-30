#!/usr/bin/env python3
"""Offline regression check for category-or-single-work corpus searching."""
from __future__ import annotations
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build
from ocr_light_cleanup import correct_ocr


def main():
    sample='The Eevelation of Christ and tlie doctrine of faitli are taught in the Church.'
    corrected,counts=correct_ocr(sample)
    assert corrected=='The Revelation of Christ and the doctrine of faith are taught in the Church.'
    assert sum(counts.values())==3
    assert correct_ocr(corrected)[0]==corrected
    untouched='Elevation modern burn bum modem connexion shew honour. In principio tlie Deus erat. Καὶ tlie λόγος. יהוה tlie.'
    assert correct_ocr(untouched)[0]==untouched
    assert correct_ocr('The words tlie-like and tlie’s are preserved.')[0]=='The words tlie-like and tlie’s are preserved.'
    assert list(build.make_sentence_records(["Faith and", "charity abide. Hope remains."])) == [
        [1, "Faith and charity abide."], [2, "Hope remains."]]
    assert list(build.make_sentence_records(["St. Paul teaches faith. Charity follows."])) == [
        [1, "St. Paul teaches faith."], [1, "Charity follows."]]
    assert list(build.make_sentence_records(["Faith did. Charity followed."])) == [
        [1, "Faith did."], [1, "Charity followed."]]
    old = {name: getattr(build, name) for name in ("ROOT", "SITE", "WORKSDIR", "CLEAN", "RECORDS")}
    try:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            build.ROOT = root
            build.SITE = root / "site"
            build.WORKSDIR = build.SITE / "works"
            build.CLEAN = root / "data" / "clean"
            build.RECORDS = root / "data" / "records"
            build.CLEAN.mkdir(parents=True)
            build.RECORDS.mkdir(parents=True)
            works = [
                {"id": "sample-sermon", "year": 1840, "title": "A Sample Sermon",
                 "category": "Sermons", "contribution": "authored"},
                {"id": "sample-introduction", "year": 1847, "title": "B Sample Introduction",
                 "category": "Introductions", "contribution": "editorial"},
                {"id": "still-pending", "year": 1850, "title": "Still Pending",
                 "category": "Sermons", "contribution": "authored"},
            ]
            (root / "bibliography.json").write_text(
                json.dumps({"works": works}), encoding="utf-8"
            )
            (build.CLEAN / "sample-sermon.txt").write_text(
                "repentance and charity " * 60, encoding="utf-8"
            )
            (build.CLEAN / "sample-introduction.txt").write_text(
                "repentance and faith " * 60, encoding="utf-8"
            )
            (build.RECORDS / "sample-introduction.json").write_text(
                json.dumps({
                    "status": "downloaded",
                    "scope_verified": True,
                    "content_scope": "pusey_preface_or_introduction_only",
                    "extraction_boundaries": {"start": "A", "end": "B"},
                }), encoding="utf-8"
            )

            build.main()
            page = (build.SITE / "index.html").read_text(encoding="utf-8")
            options = page.split('<select id="work">', 1)[1].split("</select>", 1)[0]
            assert '<option value="sample-sermon">' in options
            assert '<option value="sample-introduction">' in options
            assert "still-pending" not in options
            assert '<select id="category">' in page
            assert 'class="filter-or"' in page
            assert '<details id="and-details">' in page and '>And</summary>' in page
            assert '<details id="and-details" open' not in page
            assert 'id="and-row" class="query-row"' in page
            assert 'src="search-and2.js"' in page
            assert "style.css?v=and2" in page
            assert 'id="query-and" type="search"' in page
            assert 'id="year-from" type="number" min="1" max="9999" step="1" value="1828"' in page
            assert 'id="year-to" type="number" min="1" max="9999" step="1" value="1882"' in page
            assert 'data-years="1840,1847"' in page
            for slug in ("sample-sermon", "sample-introduction"):
                section = (build.WORKSDIR / slug / "0001.html").read_text(encoding="utf-8")
                assert f'data-pagefind-filter="work_id[content]" content="{slug}"' in section
                assert 'data-pagefind-filter="category[content]"' in section
                year = 1840 if slug == "sample-sermon" else 1847
                assert f'data-pagefind-filter="publication_year[content]" content="{year}"' in section
                sentences = json.loads((build.WORKSDIR / slug / "sentences.json").read_text(encoding="utf-8"))
                assert sentences["sections"] == 1
                assert sentences["sentences"][0][0] == 1
                assert "repentance" in sentences["sentences"][0][1]
            js = (build.SITE / "search.js").read_text(encoding="utf-8")
            assert "filters:{work_id:work.value}" in js
            assert "if(category.value)work.value='';" in js
            assert "if(work.value)category.value='';" in js
            assert "url.searchParams.set('work',work.value)" in js
            assert "year >= from && year <= to" in js
            assert "publication_year:{any:years}" in js
            assert "yearFrom.addEventListener('input',scheduleSearch)" in js
            assert "yearTo.addEventListener('input',scheduleSearch)" in js
            assert "searchSentences(q,q2,selected" in js
            assert "const q2=andDetails.open?andInput.value.trim():'';" in js
            assert "andDetails.addEventListener('toggle'" in js
            assert "andInput.addEventListener('input',scheduleSearch)" in js
            assert (build.SITE / "search-and2.js").read_text(encoding="utf-8") == js
            assert "url.searchParams.set('and',q2)" in js
            assert (build.SITE / "sentence_search.js").is_file()
            print("Search scope regression passed: work, category and inclusive publication-year filters.")
    finally:
        for name, value in old.items():
            setattr(build, name, value)


if __name__ == "__main__":
    main()
