"""Verified 1865 OPS pamphlet boundaries, including original prefaces."""
ANCHORS = [
  [
    "m032",
    "THE\n\n\nDap of Judgment."
  ],
  [
    "m101",
    "CHRIST, THE SOURCE AND RULE OF\nCHRISTIAN LOVE."
  ],
  [
    "m060",
    "THE PREACHING OF THE GOSPEL\nA PREPARATION FOR OUR LORD S COMING."
  ],
  [
    "m187",
    "GOD IS LOVE.\n\n\nWHOSO RECEIVETH ONE SUCH LITTLE CHILD"
  ],
  [
    "m053",
    "S. MATT. xviii. 5."
  ],
  [
    "m033",
    "CHASTISEMENTS NEGLECTED, FORERUNNERS OF\nGREATER,"
  ],
  [
    "m048",
    "THE BLASPHEMY AGAINST THE HOLY GHOST.\n\n\nA SERMON"
  ],
  [
    "m165",
    "DO ALL TO THE LORD JESUS.\n\n\nA SERMON.\n\n\nBY THE"
  ],
  [
    "m085",
    "THE DANGER OF RICHES:\n\n\nSEEK GOD FIRST"
  ],
  [
    "m046",
    "SERMON П.\n\n\nSEEK GOD FIRST"
  ],
  [
    "m016",
    "THE CHURCH\n\n\nTHE CONVERTER OF THE HEATHEN."
  ],
  [
    "m152",
    "Ерн. iv. 12—14."
  ]
]
FINAL = "1 Taken from a Prayer in the Service for the Ordering of Priests."
GROVE_MARKER = "[SERMON XIII — Project Canterbury transcription of the 1856 edition]"
GROVE_URL = "https://anglicanhistory.org/pusey/grove1832.html"

def explicit_occasional_spans(sources):
    src = sources.get("OPS", {})
    t = src.get("t", "")
    if not t:
        return {}
    starts = []
    for eid, a in ANCHORS:
        if t.count(a) != 1:
            raise ValueError("OPS unique source anchor missing: " + eid)
        starts.append(t.index(a))
    if starts != sorted(set(starts)) or t.count(FINAL) != 1:
        raise ValueError("OPS boundary order changed")
    finish = t.index(FINAL) + len(FINAL)
    spans = {}
    for (eid, _), start, end in zip(ANCHORS, starts, starts[1:] + [finish]):
        if not 2500 < end-start < 150000:
            raise ValueError("OPS invalid span " + eid)
        spans[eid] = dict(code="OPS", slug=src["slug"], source_title=src["label"],
            source_year=src["year"], start=start, pinned_end=end, match_score=1.0,
            method="Verified 1865 Occasional Parochial Sermons pamphlet boundaries")
    if GROVE_MARKER in t:
        start = t.index(GROVE_MARKER)
        if t.count(GROVE_MARKER) != 1 or start < finish or len(t)-start < 10000:
            raise ValueError("Invalid Grove supplement")
        spans["m035"] = dict(code="OPS", slug=src["slug"], source_title=src["label"]+" (1856 Grove transcription)",
            source_year=1856, start=start, pinned_end=len(t), match_score=1.0,
            method="Complete 1856 sermon transcription (Project Canterbury)", source_url=GROVE_URL)
    return spans
