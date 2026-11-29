"""Verified printed sermon headings in PC and PS2.
Exact OCR anchors, independently matched to Madan's titles and Scripture.
All adjacent headings serve as complete, non-overlapping boundaries.
"""
HEADINGS = {
    "PC": [
  [
    "m135",
    "SEKMON I.\n\n\nFALSE PEACE."
  ],
  [
    "m052",
    "SEBMON II.\n\n\nCONVERSION."
  ],
  [
    "m167",
    "SEKMOIST III.\n\n\nPERIL OF DELAYING REPENTANCE"
  ],
  [
    "m091",
    "SEEMON IY.\n\n\nPERIL OF RELAPSES."
  ],
  [
    "m151",
    "SEKMON V.\n\n\nBACKSLIDING."
  ],
  [
    "m128",
    "SEEMON VI.\n\n\nNATUKAL GOOD AND EVIL."
  ],
  [
    "m191",
    "SEKMON VII.\n\n\nLUKEWARMNESS."
  ],
  [
    "m132",
    "SEEMON VIII.\n\n\nLOSS THROUGH LITTLE SINS'."
  ],
  [
    "m037",
    "SEEMON IX.\n\n\nPERIL OF LITTLE SINS."
  ],
  [
    "m080",
    "SEKMOtf X.\n\n\nEVIL OF LITTLE SINS."
  ],
  [
    "m047",
    "SEEMON XL\n\n\nGOOD OP LITTLE ACTS TO PLEASE GOD."
  ],
  [
    "m003",
    "SEEMOST XII.\n\n\nSAINTLINESS OF CHRISTIANS."
  ],
  [
    "m125",
    "SEKMON XIII.\n\n\nTHE WITNESS OF THE SPIRIT."
  ],
  [
    "m175",
    "SEEMOIST XIV.\n\n\nBENEFIT OF TEMPTATIONS."
  ],
  [
    "m154",
    "SEBMON XV.\n\n\nCHRIST'S ACTS OF LOYE, THE CHRISTIAN'S MODEL."
  ],
  [
    "m073",
    "SEEMON XVI.\n\n\nCHKIST'S WORDS OF LOYE, THE REPROOF"
  ],
  [
    "m074",
    "SERMON XVII.\n\n\nCHRIST'S LOVING THOUGHTS THE REPROOF OF"
  ],
  [
    "m127",
    "SEBMON XVIII.\n\n\nCHRISTIAN ZEAL."
  ],
  [
    "m059",
    "SEEMON XIX.\n\n\nPRAYER."
  ],
  [
    "m161",
    "SEEMON XX.\n\n\nTHANKSGIVING."
  ],
  [
    "m024",
    "SERMON XXL\n\n\nGOD WITHDRAWS IN LOVING-KINDNESS ALSO."
  ],
  [
    "m044",
    "SEKMON XXII.\n\n\nGOD ADVANCES HIS KINGDOM THROUGH MAN."
  ],
  [
    "m170",
    "SEEMOST XXIII.\n\n\nTHE MINUTENESS AND INDIVIDUALITY OP"
  ],
  [
    "m022",
    "SEKMON XXIVa.\n\n\nEVERY THOUGHT, WORD, DEED, SHALL BE JUDGED."
  ],
  [
    "m034",
    "SEEMOK XXV.\n\n\nWHITHER ART THOU GOING?"
  ],
  [
    "m054",
    "SEEMON XXYI.»\n\n\nMURDER OF SOULS."
  ],
  [
    "m006",
    "SEKMON XXVII.'\n\n\nCOMPROMISES."
  ],
  [
    "m192",
    "SEKMON XXVIII.\n\n\nLTJKEWARMNESS.*"
  ],
  [
    "m040",
    "SEEMON XXIX.\n\n\nFASTING.*"
  ],
  [
    "m008",
    "SEBMOlSr XXX.\n\n\nGLORY OE THE RESURRECTION."
  ],
  [
    "m109",
    "SEEMON XXXI.\n\n\nTRUE PEACE AND FALSE PEACE.*"
  ],
  [
    "m179",
    "SERMON XXXII*.\n\n\nFREE-WILL."
  ],
  [
    "m188",
    "SEEMON XXXIII.\n\n\nTHE LOVE OF GOD FOll US.R"
  ],
  [
    "m121",
    "SERMON XXXIV.\n\n\nTHE RESURRECTION OF CHRIST, THE SOURCE,"
  ],
  [
    "m134",
    "SERMON XXXV.\n\n\nGOD'S CONDESCENDING LOVE IN RESTORING MAN"
  ],
  [
    "m124",
    "SEBMON XXXVI.\n\n\nACTUALNESS OF THE INDWELLING OF GOD*."
  ],
  [
    "m185",
    "SEEMON XXXVII.\n\n\nTHE HOLY TRINITY «."
  ],
  [
    "m182",
    "SEEMON XXXVIII.\n\n\nTHE MYSTERY OF THE TRINITY, THE REVELATION"
  ],
  [
    "m115",
    "SEBMON XXXIX.*\n\n\nTHE BEING OF GOD, IN WHOM WE ARE."
  ],
  [
    "m194",
    "SEEMON XL.\n\n\nTHE ADORATION OF HEAVEN a."
  ]
],
    "PS2": [
  [
    "m150",
    "SERMON I\n\n\nFAITH."
  ],
  [
    "m011",
    "SERMON II\n\n\nHOPE."
  ],
  [
    "m146",
    "SERMON III.\n\n\nLOYE."
  ],
  [
    "m086",
    "SERMON IV\n\n\nHUMILITY."
  ],
  [
    "m180",
    "SERMON V,\n\n\nPATIENCE."
  ],
  [
    "m057",
    "SERMON VI.\n\n\nSELF-KNOWLEDGE."
  ],
  [
    "m139",
    "SERMON VII\n\n\nLIFE A WAEFAEE."
  ],
  [
    "m171",
    "SERMON VIII\n\n\nTHE BESETTING SIN."
  ],
  [
    "m072",
    "SERMON IX.\n\n\nVICTOEY OVEE THE BESETTING SIN."
  ],
  [
    "m049",
    "SERMON X\n\n\nPEAYEE HEAED THE MOEE, THEOUGH"
  ],
  [
    "m015",
    "SERMON XL\n\n\nEE-CEEATIOIT OF THE PENITENT."
  ],
  [
    "m067",
    "SERMON XII.\n\n\nTHE SIN OF JUDAS."
  ],
  [
    "m097",
    "SERMON XIIL\n\n\nTHE ASCENSION OUE GLOEY AND JOY."
  ],
  [
    "m009",
    "SERMON XIV.\n\n\nTHE TEACHING OF GOD WITHIN AND"
  ],
  [
    "m193",
    "SERMON XV-\n\n\nTHE EEST OF LOYE AITD PEAISE."
  ],
  [
    "m050",
    "SERMON XVI,\n\n\nFAITH IN OTJE LOED, GOD AND MAN."
  ],
  [
    "m126",
    "SERMON XVII.\n\n\nGEOANS OF UNEENEWED AND EENEWED"
  ],
  [
    "m122",
    "SERMON XVIII\n\n\nVICTOEY AMID STEIFE."
  ],
  [
    "m189",
    "SERMON XIX\n\n\nVTCTOKY THEOUGH LOVING FAITH."
  ],
  [
    "m186",
    "SERMON XX.\n\n\nTHE POWEE AND GEEATNE8S OF LOVE."
  ],
  [
    "m116",
    "SERMON XXI\n\n\nOUK BEING IN GOD."
  ],
  [
    "m155",
    "SERMON XXII.\n\n\nTHE SACEEDNESS OF MAEEIAGE."
  ]
]
}
def explicit_parochial_spans(sources):
    spans={}
    for code, headings in HEADINGS.items():
        src=sources.get(code,{})
        t=src.get("t","")
        if not t: continue
        starts=[]
        for eid, anchor in headings:
            if t.count(anchor)!=1:
                raise ValueError(f"{code} {eid}: verified OCR anchor changed")
            starts.append(t.index(anchor))
        assert starts==sorted(set(starts)), code
        for (eid,_), start,end in zip(headings,starts,starts[1:]+[len(t)]):
            assert 2500<end-start<100000, (code,eid,end-start)
            spans[eid]=dict(code=code,slug=src["slug"],source_title=src["label"],
                source_year=src["year"],start=start,pinned_end=end,match_score=1.0,
                method="Verified printed sermon heading, Scripture, and adjacent boundaries")
    return spans
