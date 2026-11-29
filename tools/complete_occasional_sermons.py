#!/usr/bin/env python3
"""One-time supplement from the independently transcribed 1856 Grove edition.
Keep the original IA OCR untouched. Fail closed if the source is incomplete."""
import json, re, sys
from pathlib import Path
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sermon_verified_occasional import GROVE_MARKER, GROVE_URL, FINAL, explicit_occasional_spans
SLUG="1865-parochial-sermons-preached-and-printed-on-various-occasi"
clean=ROOT/"data"/"clean"/(SLUG+".txt")
record=ROOT/"data"/"records"/(SLUG+".json")
bib=ROOT/"bibliography.json"
text=clean.read_text(encoding="utf8")
if GROVE_MARKER not in text:
    with urlopen(Request(GROVE_URL,headers={"User-Agent":"PuseyCorpus/1.0 (historical public-domain edition)"}),timeout=60) as response:
        body=response.read()
    soup=BeautifulSoup(body,"html.parser")
    for tag in soup(["script","style","nav","header","footer"]):
        tag.decompose()
    # Paragraphs and notes are retained; remove the site's framing text.
    flat=re.sub(r"\s+"," ",soup.get_text(" ",strip=True))
    first="The glory of this latter house shall be greater than of the former"
    last="all is fallen, decayed, demolished."
    start=flat.find(first); end=flat.rfind(last)
    assert start>=0 and end>start
    assert "MDCCCLVI" in flat[:start], "Unexpected edition"
    # Retain punctuation at end and the closing quotation mark where present.
    end+=len(last)
    if flat[end:end+1] in ('"', '”'): end+=1
    excerpt=flat[start:end]
    assert "NOTE A." in excerpt and "NOTE E." in excerpt
    assert "YOU will of yourselves recollect" in excerpt
    assert 3500<len(excerpt.split())<16000, "Unexpected Grove length"
    # Paragraph boundaries on the source page, with whitespace normalized.
    paragraphs=[]
    for p in soup.find_all(["p","blockquote"]):
        if p.find(["p","blockquote"]): continue
        para=re.sub(r"\s+"," ",p.get_text(" ",strip=True)).strip()
        if para: paragraphs.append(para)
    joined="\n\n".join(paragraphs)
    jstart=joined.find(first); jend=joined.rfind(last)
    if jstart>=0 and jend>jstart:
        jend+=len(last)
        if joined[jend:jend+1] in ('"', '”'): jend+=1
        candidate=joined[jstart:jend]
        # Fall back to complete flat source if markup omits any words.
        if re.sub(r"\s+"," ",candidate)==excerpt: excerpt=candidate
    # The scan's final page is merely the Grove title. Restore its absent text,
    # preserving the scan's actual title page and removing only library card noise.
    stop=text.find("\n\n\nDATE DUE",text.index(FINAL))
    if stop>=0: text=text[:stop]
    text=text.rstrip()+"\n\n"+GROVE_MARKER+"\n\n"+excerpt+"\n"
    spans=explicit_occasional_spans({"OPS":{"t":text,"slug":SLUG,"label":"Occasional Parochial Sermons","year":1865}})
    assert len(spans)==13 and spans["m035"]["pinned_end"]==len(text)
    clean.write_text(text,encoding="utf8")
rec=json.loads(record.read_text(encoding="utf8"))
rec["ocr_coverage"]="Sermons I–XII from Internet Archive OCR; XIII supplied from the 1856 Project Canterbury transcription."
rec["notes"]="Complete 13-sermon reading text assembled from the 1865 collected edition and the independently transcribed 1856 Grove pamphlet. Original IA raw OCR retained unchanged."
rec["supplemental_source"]={"sermon_id":"m035","url":GROVE_URL,"edition_year":1856,"reason":"The collected-edition OCR ends at the Grove title page."}
rec["word_count"]=len(text.split())
record.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
catalog=json.loads(bib.read_text(encoding="utf8"))
work=next(w for w in catalog["works"] if w["id"]==SLUG)
work["notes"]=rec["notes"]
bib.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print("Verified all 13 sermon spans.")
