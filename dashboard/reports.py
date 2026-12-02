"""Sanitized, registry-bound report presentation; source bytes remain untouched."""
import hashlib,html,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote,quote
import markdown,bleach
from .evidence import FILES,resolve
from .domain import ROOT
from .report_registry import META

TAGS={'h1','h2','h3','h4','h5','h6','p','br','hr','strong','b','em','i','del','s','ul','ol','li','blockquote','code','pre','table','thead','tbody','tr','th','td','a','img','span','div','sup','sub','details','summary'}
ATTRS={'a':['href','title','rel','target'],'img':['src','alt','title','loading'],'*':['id','class'],'th':['align'],'td':['align']}

def catalog():
    result=[]
    for key,(group,title) in META.items():
        if key not in FILES:continue
        name=Path(FILES[key]).name;kind=Path(name).suffix[1:].upper()
        try:resolve(key);available=True
        except (OSError,ValueError):available=False
        result.append(dict(id=key,group=group,title=title,file_type=kind,filename=name,available=available,
            readable=kind in ['MD','TXT'],download_url='/api/evidence/'+quote(key)+'?download=1'))
    return result

def registered_link(source_key,value,image=False):
    """Only exact registered canonical files are accessible, never arbitrary relative paths."""
    parsed=urlsplit(html.unescape(value).strip())
    if parsed.scheme in ['http','https'] and parsed.netloc and not image:return value
    if parsed.scheme or parsed.netloc:return None
    fragment=('#'+parsed.fragment) if parsed.fragment else ''
    if not parsed.path:return '#report='+quote(source_key)+('&anchor='+quote(parsed.fragment) if parsed.fragment else '')
    if parsed.path.startswith('/api/evidence/'):
        key=unquote(parsed.path.removeprefix('/api/evidence/'))
        if key not in FILES:return None
    else:
        try:
            target=(resolve(source_key).parent/unquote(parsed.path)).resolve()
            key=next((k for k,v in FILES.items() if (ROOT/v).resolve()==target),None)
        except (OSError,ValueError):return None
        if key is None:return None
    suffix=Path(FILES[key]).suffix.lower()
    if image:
        return '/api/evidence/'+quote(key) if suffix in ['.png','.jpg','.jpeg','.webp'] else None
    if suffix in ['.md','.txt']:return '#report='+quote(key)+('&anchor='+quote(parsed.fragment) if parsed.fragment else '')
    return '/api/evidence/'+quote(key)+'?download=1'

class BoundHTML(HTMLParser):
    def __init__(self,key):super().__init__(convert_charrefs=False);self.key=key;self.output=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='a':
            link=registered_link(self.key,attrs.get('href',''))
            attrs={k:v for k,v in attrs.items() if k in ['title']}
            if link:
                attrs['href']=link
                if link.startswith(('https:','http:')):attrs.update(target='_blank',rel='noopener noreferrer')
            else:attrs.update(title='This file is not in the approved evidence registry',**{'class':'unavailable-link'})
        if tag=='img':
            link=registered_link(self.key,attrs.get('src',''),image=True)
            if not link:
                self.output.append('<span class="unavailable-figure">Figure unavailable: '+html.escape(attrs.get('alt','Unregistered image'))+'</span>');return
            attrs={'src':link,'alt':attrs.get('alt','Registered report figure'),'loading':'lazy'}
        self.output.append('<'+tag+''.join(' '+k+'="'+html.escape(v or '',quote=True)+'"' for k,v in attrs.items())+'>')
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if tag not in ['img','br','hr']:self.output.append('</'+tag+'>')
    def handle_data(self,data):self.output.append(html.escape(data,quote=False))
    def handle_entityref(self,name):self.output.append('&'+name+';')
    def handle_charref(self,name):self.output.append('&#'+name+';')

def render_source(key,text):
    # Protect math from Markdown emphasis, but keep it escaped and untrusted.
    maths=[]
    pattern=re.compile(r'\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|(?<!\\)\$[^\n$]+?\$|\\\([^\n]+?\\\)')
    def protect(match):
        maths.append(match.group());return 'REPORTMATHPLACEHOLDER'+str(len(maths)-1)+'TOKEN'
    chunks=re.split(r'(```[\s\S]*?```|`[^`\n]*`)',text)
    for i in range(0,len(chunks),2):chunks[i]=pattern.sub(protect,chunks[i])
    raw=markdown.markdown(''.join(chunks),extensions=['tables','fenced_code','sane_lists','toc'])
    for i,formula in enumerate(maths):raw=raw.replace('REPORTMATHPLACEHOLDER'+str(i)+'TOKEN','<span class="report-math">'+html.escape(formula)+'</span>')
    clean=bleach.clean(raw,tags=TAGS,attributes=ATTRS,protocols=['http','https'],strip=True)
    parser=BoundHTML(key);parser.feed(clean)
    return bleach.clean(''.join(parser.output),tags=TAGS,attributes=ATTRS,protocols=['http','https'],strip=True)

def read_report(key):
    path=resolve(key)
    if path.suffix.lower() not in ['.md','.txt']:raise ValueError('This evidence item is a download, not a report')
    data=path.read_bytes();text=data.decode('utf-8-sig')
    title=META.get(key,('',path.stem.replace('_',' ').title()))[1]
    content=render_source(key,text) if path.suffix.lower()=='.md' else '<pre>'+html.escape(text)+'</pre>'
    return dict(id=key,title=title,filename=path.name,source=FILES[key],sha256=hashlib.sha256(data).hexdigest(),
        html=content,download_url='/api/evidence/'+quote(key)+'?download=1')
