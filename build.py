#!/usr/bin/env python3
"""Build static corpus reader and Pagefind-ready pages from downloaded OCR.

    python build.py
    npx -y pagefind --site site
    python -m http.server 8000 -d site
"""
from __future__ import annotations
import html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import quote
from ocr_light_cleanup import correct_ocr, audit_record, VERSION as OCR_CLEANUP_VERSION

ROOT=Path(__file__).resolve().parent
SITE=ROOT/'site'
WORKSDIR=SITE/'works'
CLEAN=ROOT/'data'/'clean'
RECORDS=ROOT/'data'/'records'
CHUNK_WORDS=1000

CSS='''
:root{--ink:#25303b;--muted:#64717d;--line:#dcd8cf;--paper:#fcfbf8;--white:#fff;--accent:#765438;--soft:#f3eee5}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{font:16px/1.65 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--ink);background:var(--paper);margin:0}
a{color:#77502d}a:hover{color:#4c3117}header{background:#fff;border-bottom:1px solid var(--line);padding:15px max(24px,calc((100vw - 1050px)/2))}header .brand{font:700 22px/1.3 Georgia,serif;color:#2f302f;text-decoration:none}
header .subtitle{font-size:12px;color:var(--muted)}.wrap{max-width:1000px;margin:0 auto;padding:32px 24px 75px}.eyebrow{font-size:12px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
h1,h2,h3{font-family:Georgia,Cambria,serif;line-height:1.2}h1{font-size:clamp(30px,4.5vw,49px);margin:8px 0 12px;font-weight:500}h2{font-size:24px;font-weight:500}p.intro{color:#52616e;max-width:720px;font-size:18px}.stats{font-size:13px;color:var(--muted);margin:17px 0 28px}
.search-panel{background:#fff;border:1px solid var(--line);border-radius:10px;padding:21px;box-shadow:0 3px 16px #30201008}.query-row{display:flex;gap:12px}.query-row input{flex:1;min-width:0;padding:12px 15px;font-size:19px;border:1px solid #c9c8c3;border-radius:7px;background:white}.query-row input:focus{outline:2px solid #9c8064}.filter-row{display:flex;gap:15px;align-items:center;margin-top:12px;flex-wrap:wrap;color:var(--muted);font-size:13px}.filter-row select{max-width:100%;padding:8px;border:1px solid var(--line);border-radius:6px;background:white}.filter-row #work{width:min(100%,365px)}.filter-or{font-weight:600;color:var(--muted)}.filter-note{flex-basis:100%;font-size:12px}
.and-toggle{color:#77502d;text-decoration:underline;cursor:pointer;font:inherit;font-size:14px;margin:5px 0;display:inline-block}.and-toggle:hover{color:#4c3117}.and-toggle::-webkit-details-marker{display:none}#and-details:not([open]) #and-row{display:none!important}
.year-row{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin-top:12px;color:var(--muted);font-size:13px}.year-row input{width:85px;padding:8px;border:1px solid var(--line);border-radius:6px;background:white;color:var(--ink);font:inherit}.year-row input:focus{outline:2px solid #9c8064}.year-row input[aria-invalid="true"]{border-color:#a54c39}
.notice{color:var(--muted);font-size:13px;margin:18px 0}.results{list-style:none;padding:0;margin:0}.result{border-bottom:1px solid var(--line);padding:23px 0}.result h3{font-size:20px;margin:0 0 2px}.result h3 a{text-decoration:none}.result .meta{font-size:13px;color:var(--muted)}.result .excerpt{font-family:Georgia,Cambria,serif;font-size:17px;line-height:1.8;color:#34322e;margin:10px 0 0}.result mark,mark{background:#ffe4a5;border-radius:2px;padding:0 2px}.more{border:1px solid var(--line);background:#fff;padding:10px 18px;border-radius:7px;cursor:pointer;font:inherit;margin:24px 0}
.catalogue{margin-top:60px}.catalogue .item{display:grid;grid-template-columns:68px 1fr auto;gap:16px;align-items:start;border-bottom:1px solid var(--line);padding:12px 0}.catalogue .item .date{color:var(--muted);font-size:13px}.catalogue .item .name{font-weight:600}.catalogue .item .source{font-size:12px;color:var(--muted)}.state{font-size:12px;white-space:nowrap;color:var(--muted)}.state.ready{color:#27664a}
.reading{max-width:780px}.reading h1{font-size:32px}.reading .breadcrumbs{font-size:13px;color:var(--muted)}.reading .ocr{font:18px/1.78 Georgia,Cambria,serif;overflow-wrap:anywhere}.reading .ocr p{margin:1.05em 0}.reading .nav{display:flex;justify-content:space-between;gap:16px;padding:20px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:30px 0}.reading .sourceinfo{font-size:13px;color:var(--muted)}.sermons-button{display:inline-block;border:1px solid var(--accent);background:var(--accent);color:#fff;padding:11px 19px;border-radius:7px;font-weight:700;text-decoration:none;margin:2px 0 16px}.sermons-button:hover{background:#4c3117;color:#fff}
.collection-nav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:20px 0 18px}
.collection-nav .sermons-button{display:flex;align-items:center;justify-content:center;text-align:center;min-width:0;min-height:64px;margin:0;padding:12px 15px;line-height:1.35}
#complete-works-search{scroll-margin-top:24px}
@media(max-width:720px){.collection-nav{grid-template-columns:1fr}.collection-nav .sermons-button{min-height:0}}

@media(max-width:600px){header{padding:15px 20px}.wrap{padding:26px 18px 60px}.query-row input{font-size:16px}.filter-row{gap:9px}.filter-row #work{width:100%}.filter-row select{min-width:0}.catalogue .item{grid-template-columns:45px 1fr;gap:10px}.catalogue .item .state{grid-column:2}.result .excerpt{font-size:16px}}
'''

JS='''
import {searchWithOcrVariants} from './ocr_variants.js';
import {searchSentences} from './sentence-search-and2.js';
const input = document.querySelector('#query');
const andInput = document.querySelector('#query-and');
const andDetails = document.querySelector('#and-details');
const andToggle = document.querySelector('#and-toggle');
function showAnd(open){
  andDetails.open=open;
  andToggle.textContent=open?'Remove And':'And';
}
const category = document.querySelector('#category');
const work = document.querySelector('#work');
const yearFrom = document.querySelector('#year-from');
const yearTo = document.querySelector('#year-to');
const indexedYears = document.querySelector('#publication-years').dataset.years.split(',').filter(Boolean).map(Number);
const DEFAULT_FROM=1828, DEFAULT_TO=1882;
const count = document.querySelector('#result-count');
const results = document.querySelector('#results');
const more = document.querySelector('#more');
const params = new URLSearchParams(location.search);
const initial = params.get('q');
if (initial) input.value=initial;
const initialAnd=params.get('and');
if(initialAnd){andInput.value=initialAnd;showAnd(true);}
for(const [key,field] of [['from',yearFrom],['to',yearTo]]){
  const v=params.get(key);
  if(v!==null && /^[0-9]{1,4}$/.test(v) && Number(v)>=1)field.value=v;
}
// Restore shareable search scope, with a single work taking precedence.
const requestedWork = params.get('work');
const requestedCategory = params.get('category');
if (requestedWork && Array.from(work.options).some(o => o.value === requestedWork)) {
  work.value = requestedWork;
} else if (requestedCategory && Array.from(category.options).some(o => o.value === requestedCategory)) {
  category.value = requestedCategory;
}
let engine=null, all=[], shown=0, sequence=0, timer=null;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function loadEngine(){
  if(engine) return engine;
  try {
    // Relative import makes this compatible with GitHub Pages project subpaths.
    engine=await import('./pagefind/pagefind.js');
    const base=new URL('.',location.href).pathname;
    await engine.options({baseUrl:base,highlightParam:'highlight'});
    return engine;
  } catch(e) {
    count.textContent='The search index has not yet been generated. Run Pagefind after harvesting the texts.';
    throw e;
  }
}
async function renderMore(){
  if(!all.length) return;
  const mySequence=sequence;
  const batch=all.slice(shown,shown+20);
  shown+=batch.length;
  const data=await Promise.all(batch.map(x=>x.data()));
  if(mySequence!==sequence) return;
  for(const d of data){
    const li=document.createElement('li');li.className='result';
    // Pagefind guarantees escaped excerpt except for its own <mark> spans.
    const title=esc(d.meta?.work || d.meta?.title || 'Untitled work');
    const label=esc(d.meta?.section || '');
    const year=esc(d.meta?.year||'');
    const href=esc(d.url);
    li.innerHTML=`<h3><a href="${href}">${title}</a></h3><div class="meta">${year}${year&&label?' · ':''}${label}</div><p class="excerpt">${d.excerpt||''}</p>`;
    results.appendChild(li);
  }
  more.hidden = shown>=all.length;
}
async function runSearch(){
  const mySequence=++sequence;
  results.replaceChildren();shown=0;all=[];more.hidden=true;
  const q=input.value.trim();
  const q2=andDetails.open?andInput.value.trim():'';
  const url=new URL(location.href);
  if(q)url.searchParams.set('q',q);else url.searchParams.delete('q');
  if(q2)url.searchParams.set('and',q2);else url.searchParams.delete('and');
  if(work.value)url.searchParams.set('work',work.value);else url.searchParams.delete('work');
  if(category.value)url.searchParams.set('category',category.value);else url.searchParams.delete('category');
  const from=yearFrom.valueAsNumber, to=yearTo.valueAsNumber;
  const validFrom=Number.isInteger(from)&&from>=1&&from<=9999;
  const validTo=Number.isInteger(to)&&to>=1&&to<=9999;
  yearFrom.setAttribute('aria-invalid',String(!validFrom||(validTo&&from>to)));
  yearTo.setAttribute('aria-invalid',String(!validTo||(validFrom&&from>to)));
  if(validFrom&&from!==DEFAULT_FROM)url.searchParams.set('from',String(from));else url.searchParams.delete('from');
  if(validTo&&to!==DEFAULT_TO)url.searchParams.set('to',String(to));else url.searchParams.delete('to');
  history.replaceState(null,'',url.pathname+url.search);
  if(!validFrom||!validTo||from>to){count.textContent='Enter two valid years, with the starting year no later than the ending year.';return;}
  if(!q){count.textContent='Enter a word or phrase to search the indexed texts.';return;}
  const years=indexedYears.filter(year => year >= from && year <= to).map(String);
  if(!years.length){count.textContent='No indexed works in this publication range.';return;}
  count.textContent='Searching…';
  try{
    if(q2){
      count.textContent='Searching for both terms in the same sentence…';
      const selected={from,to,work:work.value,category:category.value};
      const matching=await searchSentences(q,q2,selected,()=>mySequence===sequence);
      if(mySequence!==sequence)return;
      all=matching;
      count.textContent=all.length.toLocaleString()+' matching sentences containing both search terms, publication years '+from+'–'+to+'. Open a result to read the surrounding passage.';
      await renderMore();
      return;
    }
    const p=await loadEngine();
    const options=work.value ? {filters:{work_id:work.value}} : category.value ? {filters:{category:category.value}} : {};
    if(mySequence!==sequence)return;
    if(years.length!==indexedYears.length){
      options.filters={...options.filters,publication_year:{any:years}};
    }
    const found=await searchWithOcrVariants(p,q,options);
    if(mySequence!==sequence)return;
    all=found?.results||[];
    const selectedWork = work.options[work.selectedIndex]?.textContent || '';
    const scope = work.value ? ` within “${selectedWork}”` : category.value ? ` in ${category.value}` : ' across the corpus';
    count.textContent=`${all.length.toLocaleString()} matching text sections${scope}, publication years ${from}–${to}. Each result identifies the work and opens the full passage.${found.additional?' Includes '+found.additional+' extra sections found through likely OCR misreadings.':''}`;
    await renderMore();
  }catch(err){if(mySequence===sequence)count.textContent=q2?'Same-sentence search is temporarily unavailable. Please refresh or try again.':'Search not yet available. Finish the harvesting and indexing steps first.';}
}
function scheduleSearch(){
  ++sequence;
  clearTimeout(timer);
  more.hidden=true;
  timer=setTimeout(runSearch,250);
}
input.addEventListener('input',scheduleSearch);
andInput.addEventListener('input',scheduleSearch);
andDetails.addEventListener('toggle',()=>{
  andToggle.textContent=andDetails.open?'Remove And':'And';
  if(andDetails.open){andInput.focus();if(andInput.value.trim())scheduleSearch();}
  else {andInput.value='';scheduleSearch();}
});
yearFrom.addEventListener('input',scheduleSearch);
yearTo.addEventListener('input',scheduleSearch);
category.addEventListener('change',()=>{
  if(category.value)work.value='';
  runSearch();
});
work.addEventListener('change',()=>{
  if(work.value)category.value='';
  runSearch();
});
more.addEventListener('click',renderMore);
if(initial)runSearch();
'''

SENTENCE_JS=r'''

const WORD='[\\p{L}\\p{N}_]';
function termText(value){
  let text=String(value).trim().replace(/\s+/g,' ');
  if(text.startsWith('"')&&text.endsWith('"')&&text.length>1)text=text.slice(1,-1).trim();
  return text;
}
function termPattern(value){
  const text=termText(value);
  if(!text)return null;
  const escaped=text.replace(/[.*+?^$(){}|[\]\\]/g,'\\$&').replace(/['’]/g,"['’]").replace(/ +/g,'\\s+');
  const left=/^[\p{L}\p{N}_]/u.test(text)?'(?<!'+WORD+')':'';
  const right=/[\p{L}\p{N}_]$/u.test(text)?'(?!'+WORD+')':'';
  return left+escaped+right;
}
const escapeHtml=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function sentenceMatcher(first,second){
  const a=termPattern(first),b=termPattern(second);
  if(!a||!b)return null;
  const firstRx=new RegExp(a,'iu'),secondRx=new RegExp(b,'iu');
  const marker=new RegExp([a,b].sort((x,y)=>y.length-x.length).join('|'),'giu');
  return sentence=>{
    if(!firstRx.test(sentence)||!secondRx.test(sentence))return null;
    let excerpt='',at=0;
    for(const m of sentence.matchAll(marker)){
      excerpt+=escapeHtml(sentence.slice(at,m.index))+'<mark>'+escapeHtml(m[0])+'</mark>';
      at=m.index+m[0].length;
    }
    return excerpt+escapeHtml(sentence.slice(at));
  };
}
let cataloguePromise;
async function getJson(url){
  const response=await fetch(url);
  if(!response.ok)throw new Error('Unable to read '+url);
  return response.json();
}
export async function searchSentences(first,second,scope,isCurrent=()=>true){
  const match=sentenceMatcher(first,second);
  if(!match)return [];
  if(!cataloguePromise)cataloguePromise=getJson('./catalogue.json').catch(error=>{cataloguePromise=null;throw error;});
  const catalogue=await cataloguePromise;
  const works=catalogue.works.filter(w=>w.status==='indexed'&&Number(w.year)>=scope.from&&Number(w.year)<=scope.to
    &&(!scope.work||w.id===scope.work)&&(!scope.category||w.category===scope.category))
    .sort((a,b)=>Number(a.year)-Number(b.year)||a.title.localeCompare(b.title));
  const grouped=new Array(works.length);
  let next=0;
  async function worker(){
    while(isCurrent()&&next<works.length){
      const index=next++,w=works[index],id=encodeURIComponent(w.id);
      const source=await getJson('./works/'+id+'/sentences.json');
      if(!isCurrent())return;
      const hits=[];
      for(const [section,sentence] of source.sentences){
        const excerpt=match(sentence);
        if(excerpt===null)continue;
        const url='./works/'+id+'/'+String(section).padStart(4,'0')+'.html?highlight='+encodeURIComponent(termText(first)+' '+termText(second));
        const data={url,excerpt,meta:{work:w.title,year:String(w.year),section:'Section '+section+' of '+source.sections}};
        hits.push({data:async()=>data});
      }
      grouped[index]=hits;
    }
  }
  await Promise.all(Array.from({length:Math.min(6,works.length)},()=>worker()));
  return isCurrent()?grouped.flat():[];
}
'''

READER_JS='''
// Mark the query in the opened passage. No external libraries required.
const q=new URLSearchParams(location.search).get('highlight');
if(q && 'TreeWalker' in window){
 const tokens=(q.match(/[\\p{L}\\p{N}]+/gu)||[]).filter(t=>t.length>=2).slice(0,8);
 const root=document.querySelector('.ocr');
 if(root&&tokens.length){
  const rx=new RegExp(tokens.map(x=>x.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')).join('|'),'gi');
  const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const found=[];
  while(walk.nextNode())if(walk.currentNode.textContent && rx.test(walk.currentNode.textContent)){found.push(walk.currentNode);rx.lastIndex=0;}
  for(const node of found){
   const frag=document.createDocumentFragment();let at=0;const s=node.textContent;rx.lastIndex=0;
   for(const m of s.matchAll(rx)){
    if(m.index>at)frag.appendChild(document.createTextNode(s.slice(at,m.index)));
    const mark=document.createElement('mark');mark.textContent=m[0];frag.appendChild(mark);at=m.index+m[0].length;
   }
   if(at<s.length)frag.appendChild(document.createTextNode(s.slice(at)));
   node.parentNode.replaceChild(frag,node);
  }
  document.querySelector('mark')?.scrollIntoView({block:'center'});
 }
}
'''

def strip_google_books_front_matter(text):
    """Remove the modern Google Books scanning preamble from reader output only.

    The original OCR is never modified. Require a distinctive opening sentence,
    the 'About Google Book Search' heading and a terminal Google Books URL
    within the first 6,500 characters. OCR often renders that URL as
    'at |http: //books .google .com/I', so ordinary URL matching misses it.
    """
    head, tail = text[:12000], text[12000:]
    start_rx = re.compile(r"(?i)this\s+is\s+a\s+digital\s+copy\s+of\s+a\s+book")
    about_rx = re.compile(r"(?i)about\s+google\s+book\s+search")
    url_rx = re.compile(
        r"(?im)^\s*(?:at\s+)?[|I]?\s*(?:https?\s*:\s*//\s*)?"
        r"books\s*\.\s*google\s*\.\s*com\s*/?[|I]?\s*$"
    )
    for _ in range(3):
        start = start_rx.search(head[:500])
        if not start:
            break
        about = about_rx.search(head, start.end())
        if not about or about.start() - start.start() > 5800:
            break
        terminal = url_rx.search(head, about.end())
        if not terminal or terminal.end() - start.start() > 6500:
            break  # Preserve ambiguous material.
        # Some scans put a standalone Google watermark immediately before the notice.
        prefix = head[:start.start()]
        prefix = re.sub(r"(?i)(?:^|\n)\s*Google\s*\n\s*$", "\n", prefix)
        head = prefix + "\n\n" + head[terminal.end():]
    return head + tail


def make_chunks(text,target=CHUNK_WORDS):
    # OCR line wrapping is not paragraph structure; reflow single newlines only.
    text=text.replace('\f','\n\n')
    text=re.sub(r'(?<!\n)\n(?!\n)',' ',text)
    text=re.sub(r'[ \t]{2,}',' ',text)
    matches=list(re.finditer(r'\S+',text))
    for i in range(0,len(matches),target):
        span=matches[i:i+target]
        if not span:break
        yield text[span[0].start():span[-1].end()]


# The sentence index is separate from Pagefind and preserves existing section URLs.
# Rejoin all existing reading chunks before segmentation, so a sentence crossing
# a 1,000-word reading boundary is neither lost nor counted twice.
_SENTENCE_END=re.compile(r"""[.!?]+["'”’)\]]*\s+""")
_ABBREVIATION=re.compile(r"""(?:(?i:\b(?:Mr|Mrs|Ms|Dr|Rev|St|S|Prof|Bp|Bps|Fr|Gen|Exod|Lev|Num|Deut|Josh|Judg|Sam|Chron|Ps|Pss|Prov|Eccl|Isa|Jer|Ezek|Dan|Matt|Jn|Rom|Cor|Gal|Eph|Phil|Col|Thess|Tim|Heb|Jas|Pet|Apoc|vol|vols|chap|ch|pp|p|cf|viz|i\.e|e\.g|no|nos|etc|trans|ed|ibid|op|cit|al|sc|sqq|sq|ff|fol|lib|cap))|\b[A-Z]|\b[IVXLCDM]+)\.$""")

def make_sentence_records(chunks):
    parts=[]
    ends=[]
    offset=0
    for chunk in chunks:
        part=re.sub(r'\s+',' ',chunk).strip()
        if not part:
            continue
        parts.append(part)
        offset+=len(part)
        ends.append(offset)
        offset+=1
    text=' '.join(parts)
    start=0
    section=0
    for boundary in _SENTENCE_END.finditer(text):
        stop=boundary.end()
        punct=boundary.group().rstrip()
        # Common scholarly abbreviations, Roman numerals and initials are not
        # sentence ends. Other punctuation follows the printed OCR.
        prefix=text[max(start,boundary.start()-35):boundary.start()+1]
        if punct.startswith('.') and not punct.startswith('..') and _ABBREVIATION.search(prefix):
            continue
        while section+1<len(ends) and start>=ends[section]:
            section+=1
        sentence=text[start:stop].strip()
        if sentence:
            yield [section+1,sentence]
        start=stop
    if start<len(text):
        while section+1<len(ends) and start>=ends[section]:
            section+=1
        sentence=text[start:].strip()
        if sentence:
            yield [section+1,sentence]


def render_paragraphs(s):
    parts=re.split(r'\n\s*\n+',s.strip())
    return '\n'.join(f'<p>{html.escape(p.strip())}</p>' for p in parts if p.strip())

def frame(title,content,script='',metadata=''):
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>{metadata}<link rel="stylesheet" href="{script}style.css?v=and2"></head><body><header><a class="brand" href="{script}index.html">The Pusey Corpus</a><div class="subtitle">A full-text concordance of the works of E. B. Pusey (1800–1882) · <a href="{script}sermons/index.html">Sermons</a></div></header>{content}</body></html>'''

def main():
    catalog=json.loads((ROOT/'bibliography.json').read_text(encoding='utf8'))['works']
    # Rebuild reading pages from scratch: obsolete pages must never remain searchable.
    # Especially important when a full translated work has been replaced by an
    # approved introduction-only excerpt.
    SITE.mkdir(exist_ok=True)
    if WORKSDIR.exists():
        shutil.rmtree(WORKSDIR)
    WORKSDIR.mkdir(exist_ok=True)
    (SITE/'style.css').write_text(CSS,encoding='utf8')
    (SITE/'search.js').write_text(JS,encoding='utf8')
    (SITE/'search-and2.js').write_text(JS,encoding='utf8')
    (SITE/'sentence_search.js').write_text(SENTENCE_JS,encoding='utf8')
    (SITE/'sentence-search-and2.js').write_text(SENTENCE_JS,encoding='utf8')
    (SITE/'reader.js').write_text(READER_JS,encoding='utf8')
    (SITE/'.nojekyll').touch()
    indexed=[];rows=[];total_words=0;section_total=0
    ocr_audit=[]
    for work in catalog:
        slug=work['id']
        txt=CLEAN/(slug+'.txt')
        rec_file=RECORDS/(slug+'.json')
        rec=json.loads(rec_file.read_text(encoding='utf8')) if rec_file.exists() else {}
        status=rec.get('status','not downloaded')
        # Fail closed on texts written by other authors. A translated or edited
        # volume is not Pusey's prose merely because he wrote its introduction.
        # Such entries are indexed ONLY when a separately extracted, reviewed
        # passage has been supplied, with explicit scope and provenance.
        scope_required = {
            'translation': 'pusey_translator_introduction_only',
            'editorial': 'pusey_preface_or_introduction_only',
            'mixed': 'pusey_authored_passages_only',
        }.get(work.get('contribution', 'authored'))
        excerpt_approved = (not scope_required or (
            rec.get('scope_verified') is True
            and rec.get('content_scope') == scope_required
            and bool(rec.get('extraction_boundaries'))
        ))
        if txt.exists() and work.get('index_by_default',True) and excerpt_approved:
            source=strip_google_books_front_matter(txt.read_text(encoding='utf8'))
            source, correction_counts = correct_ocr(source)
            chunks=list(make_chunks(source))
            if not chunks: status='empty text'
            else:
                place=WORKSDIR/slug
                place.mkdir(exist_ok=True)
                ocr_audit.append(audit_record(slug,work['title'],correction_counts))
                (place/'text.txt').write_text(source,encoding='utf8')
                (place/'sentences.json').write_text(json.dumps({'sections':len(chunks),'sentences':list(make_sentence_records(chunks))},ensure_ascii=False,separators=(',',':')),encoding='utf8')
                # Remove obsolete numbered pages on rebuild.
                for old in place.glob('*.html'):old.unlink()
                wc=len(re.findall(r'\b\w+\b',source))
                total_words+=wc
                section_total+=len(chunks)
                indexed.append({'id':slug,'title':work['title'],'year':work['year'],'category':work['category'],'words':wc,'sections':len(chunks),'source':rec.get('scan_url','')})
                for i,chunk in enumerate(chunks,1):
                    meta=f'''<meta data-pagefind-meta="work[content]" content="{html.escape(work['title'],quote=True)}"><meta data-pagefind-meta="year[content]" content="{work['year']}"><meta data-pagefind-filter="publication_year[content]" content="{work['year']}"><meta data-pagefind-meta="section[content]" content="Section {i} of {len(chunks)}"><meta data-pagefind-filter="category[content]" content="{html.escape(work['category'],quote=True)}"><meta data-pagefind-filter="work_id[content]" content="{html.escape(slug,quote=True)}">'''
                    navleft=f'<a href="{i-1:04d}.html">← Previous section</a>' if i>1 else '<span></span>'
                    navright=f'<a href="{i+1:04d}.html">Next section →</a>' if i<len(chunks) else '<span></span>'
                    scan=f'<a href="{html.escape(rec["scan_url"],quote=True)}" target="_blank" rel="noopener">Original scanned edition</a>' if rec.get('scan_url') else 'Source scan not recorded'
                    edition_notice = f' · OCR source printed {work["source_edition_year"]} (reprint)' if work.get('source_edition_year') else ''
                    year_label = (f'Sermons preached by {work["sermons_latest_preached_year"]}' if work.get('sermons_latest_preached_year') else f'First published {work["year"]}')
                    revision_notice = f' · revised {work["revised_edition_year"]}' if work.get('revised_edition_year') else ''
                    body=f'''<main class="wrap reading"><div class="breadcrumbs"><a href="../../index.html">Search corpus</a> / {work['year']} / Section {i} of {len(chunks)}</div><h1>{html.escape(work['title'])}</h1><p class="sourceinfo">{year_label}{revision_notice}{edition_notice} · {html.escape(work['category'])} · {scan}</p><div class="nav">{navleft}{navright}</div><article class="ocr" data-pagefind-body>{render_paragraphs(chunk)}</article><div class="nav">{navleft}{navright}</div></main><script src="../../reader.js" defer></script>'''
                    (place/f'{i:04d}.html').write_text(frame(f'{work["title"]} — {i}',body,'../../',meta),encoding='utf8')
                status='indexed'
        elif txt.exists() and not excerpt_approved:
            status='excluded: needs verified Pusey-only excerpt'
        elif txt.exists() and not work.get('index_by_default',True):
            status='downloaded, excluded duplicate'
        rows.append({'year':work['year'],'title':work['title'],'status':status,'category':work['category'],'id':slug,'scan_url':rec.get('scan_url',''),'source_edition_year':work.get('source_edition_year')})
    (SITE/'catalogue.json').write_text(json.dumps({'bibliography_count':len(catalog),'indexed_works':len(indexed),'word_count':total_words,'section_count':section_total,'works':rows},indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    blocks=[]
    for row in rows:
        ready=row['status']=='indexed'
        text=html.escape(row['title'])
        if ready:text=f'<a href="works/{row["id"]}/0001.html">{text}</a>'
        label='Indexed' if ready else ('Pusey introduction only: awaiting extraction' if 'needs verified Pusey-only excerpt' in row['status'] else ('Duplicate edition' if 'duplicate' in row['status'] else 'Awaiting OCR'))
        blocks.append(f'''<div class="item"><span class="date">{row['year']}</span><div class="name">{text}<div class="source">{html.escape(row['category'])}{' · OCR source: '+str(row['source_edition_year'])+' reprint' if row.get('source_edition_year') else ''}</div></div><span class="state {'ready' if ready else ''}">{label}</span></div>''')
    cats=sorted({w['category'] for w in catalog})
    select=''.join(f'<option value="{html.escape(c,quote=True)}">{html.escape(c)}</option>' for c in cats)
    # Only indexed works are selectable; pending OCR and excluded duplicates are omitted.
    work_options=''.join(
        f'<option value="{html.escape(w["id"],quote=True)}">{html.escape(w["title"])} ({w["year"]})</option>'
        for w in sorted(indexed,key=lambda w:(w['title'].casefold(),w['year'],w['id']))
    )
    if indexed:
        indexed_years=','.join(str(year) for year in sorted({w['year'] for w in indexed}))
        search='''<section id="complete-works-search" class="search-panel"><label for="query" class="eyebrow">Search the corpus</label><div class="query-row"><input id="query" type="search" placeholder="Enter a word or phrase…" autocomplete="off" spellcheck="false"></div><details id="and-details"><summary id="and-toggle" class="and-toggle">And</summary><div id="and-row" class="query-row"><input id="query-and" type="search" aria-label="Second word or phrase in the same sentence" placeholder="And also in the same sentence…" autocomplete="off" spellcheck="false"></div></details><div class="filter-row"><label for="category">Category:</label><select id="category"><option value="">All categories</option>'''+select+'''</select><span class="filter-or" aria-hidden="true">or</span><label for="work">Work:</label><select id="work"><option value="">All works</option>'''+work_options+'''</select><span class="filter-note">Choose a category or one work. Original OCR may contain recognition errors.</span></div><div class="year-row" id="publication-years" data-years="'''+indexed_years+'''"><span>Publication years:</span><label for="year-from">From</label><input id="year-from" type="number" min="1" max="9999" step="1" value="1828"><label for="year-to">to</label><input id="year-to" type="number" min="1" max="9999" step="1" value="1882"></div></section><p id="result-count" class="notice" role="status">Enter a word or phrase to search the indexed texts.</p><ol id="results" class="results"></ol><button id="more" class="more" hidden>Show 20 more results</button><script type="module" src="search-and2.js"></script>'''
    else:
        search='<section id="complete-works-search" class="search-panel"><p><strong>Corpus is not indexed yet.</strong> The collection framework and bibliography are in place. Run the harvester to download OCR and rebuild the site, then run Pagefind to enable search.</p></section>'
    body=f'''<main class="wrap"><div class="eyebrow">The Digital Concordance</div><h1>The Works of E. B. Pusey</h1><p class="intro">Search Pusey’s own writings across theology, sermons, tracts, commentary, and correspondence. For translated or edited works, only his personally written introduction or preface is included. Search results identify the work immediately and open the text in full context.</p><nav class="collection-nav" aria-label="Explore the collections"><a class="sermons-button" href="#complete-works-search">Complete Works</a><a class="sermons-button" href="sermons/index.html">Sermons</a><a class="sermons-button" href="liddon/index.html">Liddon's Biography</a></nav><div class="stats">{len(indexed)} works indexed · {total_words:,} searchable words · {section_total:,} reading sections · {len(catalog)} bibliography items</div>{search}<section class="catalogue"><h2>Bibliography &amp; collection progress</h2><p class="notice">Based on the Bibliography of Major Works by Ben Jefferies, extracted from the Falconer Madan Bibliography at the end of Liddon's biography of E.B. Pusey</p>{''.join(blocks)}</section></main>'''
    (SITE/'index.html').write_text(frame('The Pusey Corpus | Search',body),encoding='utf8')
    # Independent index drawn from Madan's Appendix B. No source text changes.
    import sermon_library
    sermon_library.write_site(ROOT,SITE)
    sermon_audit_path=SITE/'sermons'/'ocr-cleanup-report.json'
    sermon_audit=json.loads(sermon_audit_path.read_text(encoding='utf8'))['sermons'] if sermon_audit_path.exists() else []
    report={'version':OCR_CLEANUP_VERSION,'works':ocr_audit,'sermons':sermon_audit,'work_count':len(ocr_audit),'sermon_count':len(sermon_audit),'work_replacements':sum(r['replacements'] for r in ocr_audit),'sermon_replacements':sum(r['replacements'] for r in sermon_audit)}
    (SITE/'ocr-cleanup-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('LIGHT OCR CLEANUP '+json.dumps({k:v for k,v in report.items() if k not in ('works','sermons')}))
    import liddon_library
    liddon_library.build()
    print(f'Built {len(indexed)} works / {section_total} HTML sections / {total_words:,} words into {SITE}')
    if not indexed:print('Search index not generated: first harvest OCR using harvest.py.')
    else:print('NEXT: npx -y pagefind --site site   (needs Node.js and network access to npm)')

if __name__=='__main__':main()
