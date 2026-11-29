#!/usr/bin/env python3
"""One-time repository-wide audit of unresolved Madan entries.
Search all original and clean OCR files and every Liddon chapter for distinctive
titles, alternative OCR spellings, Biblical citations and verse incipits.
Do not treat a quotation or a passing reference as a complete sermon.
"""
import json,re,sys,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sermon_verified_parochial import HEADINGS
data=json.loads((ROOT/"site/sermons/catalogue.json").read_text("utf8"))["entries"]
by_id={e["id"]:e for e in data}
for ids in HEADINGS.values():
    for eid,_ in ids:
        assert by_id[eid]["status"]=="available", (eid,by_id[eid])
assert len(data)==195
remaining=[e for e in data if e["status"]!="available"]
assert {e['id'] for e in remaining}=={'m039','m083','m084'}, remaining
print("REMAINING:",json.dumps([(e["id"],e["title"],e["scripture"],e["refs"]) for e in remaining],ensure_ascii=False))
# Require a distinct title or biblical text, not merely a common word.
PATTERNS={
 "m023":[r"song of solomon.{0,30}(?:ii|2)[., :]+10\b",r"(?:arise|rise) up,? my love.{0,35}(?:fair one|come away)",r"my beloved spake.{0,45}rise"],
 "m039":[r"(?m)^\s*HELL[. ]*\s*$",r"(?:matt(?:hew)?\.?|s\. matt)\s*(?:iii|3)[., :]+10\b",r"ax[e]?\s+is laid unto the root of the trees",r"every tree which bringeth not forth good fruit"],
 "m083":[r"search(?:ing)?\s+of\s+the\s+heart",r"(?:luke)\s*(?:xviii|18)[., :]+11\b",r"pharisee stood and prayed thus with himself"],
 "m084":[r"pharisee and (?:the )?publican",r"luke\s*(?:xviii|18)[., :]+14\b",r"this man went down to his house justified"],
 "m100":[r"john\s*(?:xiii|13)[., :]+34\b",r"a new commandment i give unto you"],
 "m111":[r"acts\s*(?:ii|2)[., :]+37(?:\D+38)?\b",r"pricked in their heart",r"repent,? and be baptiz(?:ed|ecl) every one of you"],
 "m198":[r"love of god.{0,25}holy ghost.{0,30}individual souls",r"holy ghost.{0,25}individual souls",r"love of (?:god|the) holy ghost"],
}
# Also match a potential title distorted by line breaks or punctuation. Search
# case-insensitively in both original OCR and flattened whitespace.
files=sorted(list((ROOT/"data/clean").glob("*.txt"))+list((ROOT/"data/raw").glob("*.txt"))+list((ROOT/"data/liddon").glob("*.json")))
report={"files_scanned":len(files),"remaining":[]}
for e in remaining:
    eid=e["id"]; patterns=PATTERNS.get(eid,[])
    if not patterns:
        patterns=[re.escape(e["title"])]
    hits=[]
    for f in files:
        try:
            t=json.loads(f.read_text("utf8"))["text"] if f.suffix==".json" else f.read_text("utf-8-sig",errors="replace")
        except (ValueError,KeyError): continue
        # Preserve original offsets and line boundaries; allow spaces to match
        # punctuation/newlines within citation and title phrases.
        for p in patterns:
            p=p.replace(" ",r"\s+")
            for m in re.finditer(p,t,re.I if "HELL[" not in p else 0):
                start=m.start()
                context=t[max(0,start-280):min(len(t),m.end()+400)]
                before=t[max(0,start-200):start]
                after=t[m.end():m.end()+280]
                strong=bool(re.search(r"(?im)^\s*(?:S[EA][A-Z]{3,8}|SERMON)\s+[IVXLCDM0-9]+[.,*]?\s*$",before) or re.search(r"(?im)^\s*(?:A SERMON|PREACHED AT|PREACHED ON|PREACHED BEFORE)\b",after))
                hits.append({"path":str(f.relative_to(ROOT)),"offset":start,"pattern":p,"heading_context":strong,"context":context})
    hits.sort(key=lambda h:(not h["heading_context"],"/clean/" not in h["path"],h["path"],h["offset"]))
    report["remaining"].append({"id":eid,"title":e["title"],"scripture":e["scripture"],"total_hits":len(hits),"hits":hits})
    print(f"AUDIT {eid}: {len(hits)} phrase/citation occurrences, {sum(h['heading_context'] for h in hits)} sermon-heading contexts")
    for h in hits[:8]:
        print(h["path"],h["offset"]," ".join(h["context"].split())[:360])
out=ROOT/"data/sermons/final_repository_audit.json"
out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
print(f"Scanned {len(files)} source texts.")
