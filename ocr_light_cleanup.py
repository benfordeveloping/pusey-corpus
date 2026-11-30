"""Light, reversible OCR cleanup for English-language Pusey reading copies.

Historical word-pair evidence: Underwood/Auvil CorrectionRules.txt and
Anterotesis OCR-Support English-corrections.txt; the small allowlist below
was manually screened for optical confusions and supplemented for Pusey.
No dictionary-driven guessing, variant spelling normalization, or rewrites.
Only whole tokens in nearby English context qualify. No source files change.
"""
from collections import Counter
import re

VERSION = "light-english-ocr-v1"
PAIRS = """
tbe the
tlie the
witli with
tliis this
whicli which
tliey they
tbat that
tlieir their
liave have
hfe life
whieh which
0ther other
sucli such
tbey they
tliem them
wliat what
tliere there
httle little
onlv only
1ndeed indeed
witb with
tbis this
tlian than
tbeir their
tlien then
conld could
iuto into
tliese these
sliall shall
0nly only
eacli each
otlier other
wonld would
everv every
tbem them
botli both
1nstead instead
mucli much
abont about
wliere where
sliould should
tliose those
wliile while
whicb which
hght light
througli through
deatli death
thougli though
tlirough through
witliout without
miglit might
shonld should
flrst first
sucb such
agaiust against
liimself himself
tliy thy
witliin within
agamst against
beheve believe
alwavs always
tlius thus
tliough though
anotlier another
thce thee
churcli church
thongh though
tbere there
tban than
liaving having
tliee thee
withont without
throngh through
notliing nothing
eveu even
otber other
tliird third
wliose whose
sometliing something
hving living
cliurch church
holv holy
liglit light
liath hath
kuow know
tbee thee
tben then
havmg having
otliers others
thouglit thought
nnto unto
giveu given
tbese these
inlo into
rehgion religion
chureh church
fatlier father
takeu taken
withiu within
eartli earth
tlierefore therefore
cliildren children
faitli faith
tlus thus
hatli hath
eitlier either
trutli truth
necessarv necessary
rehgious religious
tliought thought
nothmg nothing
w1th with
haviug having
amoug among
onght ought
wliether whether
thmg thing
cliild child
thls this
wbere where
thmgs things
mucb much
tbose those
betweeu between
becanse because
thonght thought
whetlier whether
auother another
perliaps perhaps
tliemselves themselves
uever never
alreadv already
iove love
wlth with
eacb each
beheved believed
togetlier together
preseut present
secoud second
natnre nature
ouglit ought
f1rst first
thiug thing
thcm them
th1s this
thcir their
glorv glory
ofteu often
trnth truth
thcy they
botb both
praver prayer
0ften often
cathohc catholic
sbould should
brotlier brother
hnman human
mdeed indeed
neitlier neither
thiugs things
deatb death
makmg making
wh1ch which
nothiug nothing
mercv mercy
1tself itself
oflen often
hatb hath
migbt might
wbile while
jndgment judgment
havc have
churcb church
divme divine
lioly holy
liuman human
humau human
unlo unto
cburch church
faitb faith
takmg taking
iudeed indeed
haptism baptism
accordiug according
anytliing anything
witbin within
diviue divine
doclrine doctrine
heaveu heaven
faitliful faithful
somethmg something
ligbt light
the1r their
sonls souls
makiug making
whcn when
kmgdom kingdom
tbing thing
hononr honour
up0n upon
humhle humble
eartb earth
werc were
lionour honour
tliine thine
natnral natural
religiou religion
therc there
thcre there
lheir their
whlch which
womau woman
tliroughout throughout
witbout without
morc more
livmg living
vcry very
givmg giving
througliout throughout
saiut saint
wbose whose
othcr other
l1fe life
eilher either
thouglits thoughts
aftcr after
lierself herself
charitv charity
perfecl perfect
lifc life
childreu children
tlioughts thoughts
fr0m from
calhng calling
grcat great
pravers prayers
heloved beloved
anotber another
int0 into
anvthing anything
ohedience obedience
thcn then
tbird third
necessitv necessity
thougb though
anyth1ng anything
wherc where
beheving believing
conceming concerning
whcre where
tbrough through
otbers others
trinitv trinity
vvithout without
througb through
fatber father
trutb truth
tbough though
eitber either
thcse these
thesc these
perbaps perhaps
thosc those
tbings things
pcople people
hrethren brethren
llfe life
notbing nothing
powcr power
ougbt ought
hohness holiness
christianitv christianity
cvery every
cbild child
heavenlv heavenly
1ight light
dcath death
ohedient obedient
1nto into
divinitv divinity
evcry every
humanitv humanity
diff1cult difficult
l1ttle little
makc make
read1ng reading
accordmg according
aiid and
ancl and
bcfore before
beeause because
betweeri between
chnrch church
cburches churches
churcbes churches
difficult1es difficulties
difficultics difficulties
diffcrence difference
diffcrent different
differcnce difference
differcnt different
differencc difference
divinc divine
notvvithstanding notwithstanding
notwithstandiiig notwithstanding
notwithstandirig notwithstanding
notwithstandlng notwithstanding
notwithstariding notwithstanding
notwithstauding notwithstanding
notwitlistanding notwithstanding
pumshment punishment
punisbment punishment
punishinent punishment
punishmcnt punishment
punishmenf punishment
punishmenl punishment
punishmeut punishment
punishnient punishment
punishrnent punishment
receivmg receiving
saiiit saint
sueh such
takiug taking
tbemselves themselves
tliat that
uotwithstanding notwithstanding
vvere were
vvhat what
vvhen when
vvhere where
vvhich which
vvithin within
vvith with
vvriting writing
vvritten written
wbich which
wlien when
wliich which
wlthin within
wlthout without
writmg writing
Eevelation Revelation
Kevelation Revelation
Revelatlon Revelation
Reve1ation Revelation
Revelatiou Revelation
Eomans Romans
Komans Romans
Eesurrection Resurrection
Eedeemer Redeemer
Eedemption Redemption
Eighteousness Righteousness
Eepentance Repentance
Chrlst Christ
Chnst Christ
Clirist Christ
Cliristian Christian
Cliristians Christians
Chrlstian Christian
Jcsus Jesus
Jesns Jesus
G0d God
L0rd Lord
Scriptnre Scripture
Scriptnres Scriptures
Apostlc Apostle
Apostlcs Apostles
Eucharistlc Eucharistic
Baptlsm Baptism
1ove love
l0ve love
faifh faith
faithfnl faithful
faithfnlness faithfulness
repentauce repentance
forgiveuess forgiveness
salvatiou salvation
justificatiou justification
sanctificatiou sanctification
righteonsness righteousness
righteousuess righteousness
incarnatiou incarnation
resurrectiou resurrection
redemptiou redemption
sacrameut sacrament
sacrameuts sacraments
communiou communion
conscieuce conscience
commandmeut commandment
commandmeuts commandments
everlastiug everlasting
blessiug blessing
sufferiug suffering
sufferiugs sufferings
"""
RULES = dict(line.split() for line in PAIRS.splitlines() if line.strip())
# Preserve title case; do not invent lowercase versions of proper-name rules
# or change all-capitals headings.
for bad, good in list(RULES.items()):
    if bad.islower() and good.islower():
        RULES.setdefault(bad[0].upper()+bad[1:], good[0].upper()+good[1:])
# Exact whole tokens, including Unicode word boundaries; avoid touching parts
# of hyphenated forms, apostrophe words, identifiers, or accented tokens.
TOKEN = re.compile(r"(?<![\w'’\-])(?:" + "|".join(
    re.escape(w) for w in sorted(RULES, key=lambda x: (-len(x), x))
) + r")(?![\w'’\-])")
WORDS = re.compile(r"[^\W\d_]+", re.UNICODE)
# Distinctively English function words, not ambiguous Latin forms (in, a, etc.).
ANCHORS = frozenset("""the and that this these those with which their there
where were when what while whose whether without within them then than thus
thou thee thy thine they from have hath having would should could shall must
might ought such much many some every very only also upon unto into because
before after therefore through though throughout ourselves himself herself
themselves itself yourself together against between among another other
others neither either both each our your his her its are was is not""".split())

def correct_ocr(text):
    """Return (corrected text, exact pair counts); no changes to source."""
    counts = Counter()
    def replace(match):
        bad = match.group()
        left = WORDS.findall(text[max(0,match.start()-150):match.start()])[-7:]
        right = WORDS.findall(text[match.end():match.end()+150])[:7]
        # Require two distinct recognizable English context words; this is
        # intentionally a high-recall safeguard for multilingual footnotes,
        # not a claim to reliably identify every language or quotation.
        neighbors = left+right
        if len({w.lower() for w in neighbors} & ANCHORS) < 2:
            return bad
        # Avoid Greek/Hebrew/Cyrillic surroundings and visibly multilingual
        # fragments directly adjacent to a suspicious token.
        if any(any(("\u0370" <= c <= "\u052f") or ("\u0590" <= c <= "\u08ff") for c in w)
               for w in (left[-2:]+right[:2])):
            return bad
        good=RULES[bad]
        counts[(bad,good)]+=1
        return good
    return TOKEN.sub(replace,text), counts

def audit_record(ident,title,counts):
    return {"id":ident,"title":title,"replacements":sum(counts.values()),
            "pairs":[{"from":bad,"to":good,"count":n}
                     for (bad,good),n in sorted(counts.items(),key=lambda item:(-item[1],item[0]))]}
