"""Assemble the public reading room from vetted, dated editions. No API key needed."""
import datetime as dt
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / '_site'
LIMITS = dict(pmid=12,category=10,title=1200,zh=80,journal=180,date=10,added=10,
              design=65,authors=180,summary=440,why=300,focus=300,topic=50,level=2,doi=320,pmcid=15)


def require(value, context):
    if not value:
        raise ValueError(context)


def compile_issues(paths, samples):
    ids = {a['id'] for a in samples}
    dois = {a['doi'].lower() for a in samples if a.get('doi')}
    rows = []
    for seq, path in enumerate(sorted(paths), 1):
        raw = json.loads(path.read_text(encoding='utf-8'))
        day = dt.date.fromisoformat(path.stem)
        require(set(raw) == {'date','items'} and raw['date']==day.isoformat(), path.name)
        require(isinstance(raw['items'], list) and 1<=len(raw['items'])<=5, path.name)
        for i, a in enumerate(raw['items']):
            context = f'{day} article {i+1}'
            require(set(a) <= set(LIMITS) and set(LIMITS)-{'pmcid'} <= set(a), context)
            for k,v in a.items():
                require(isinstance(v,str) and (k=='doi' or v.strip()) and len(v)<=LIMITS[k],context+' '+k)
            require(re.fullmatch(r'[1-9]\d{0,11}',a['pmid']) and a['pmid'] not in ids,context+' PMID')
            require('pmcid' not in a or re.fullmatch(r'PMC\d{1,12}',a['pmcid']),context+' PMCID')
            doi=a['doi'].strip().lower()
            require(not doi or re.fullmatch(r'10\.\d{4,9}/\S+',doi) and doi not in dois,context+' DOI')
            require(a['level'] in ('摘要','全文'),context+' basis')
            require(a['category'] in (('头条',) if i==0 else ('新进展','经典重读','科研研习')), context+' section')
            require(re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?',a['date']),context+' publication')
            publication = dt.date.fromisoformat((a['date']+'-01-01')[:10])
            age=(day-dt.date.fromisoformat(a['added'])).days
            require(publication<=day and age>=0,context+' dates')
            require(age<=6 or a['category'] in ('经典重读','科研研习'),context+' date window')
            ids.add(a['pmid'])
            if doi: dois.add(doi)
        rows.append(dict(number=seq,**raw))
    require(rows,'No valid editions')
    return {'issues':rows[::-1]}


def main():
    OUTPUT.mkdir(exist_ok=True)
    require(not any(OUTPUT.iterdir()), 'Use a new empty _site directory')
    with ZipFile(ROOT/'reader.zip') as archive:
        for entry in archive.namelist():
            p=Path(entry)
            require(not p.is_absolute() and '..' not in p.parts and not any(v.startswith('.') for v in p.parts), entry)
            require(p.parts[0] in ('index.html','shelf-audit.html','press','editions','reader','fulltext','CREDITS.txt'),entry)
            require('thesis' not in entry and 'private' not in entry,entry)
        archive.extractall(OUTPUT)
    cat=next((OUTPUT/'press').glob('catalogue-*.js')).read_text(encoding='utf-8')
    samples=json.loads(cat.split('=',1)[1].strip().rstrip(';'))['samples']
    editions=compile_issues(ROOT.glob('????-??-??.json'),samples)
    (OUTPUT/'morning.json').write_text(json.dumps(editions,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    (OUTPUT/'.nojekyll').touch()
    print('Editions:',len(editions['issues']),'Latest:',editions['issues'][0]['date'])


if __name__=='__main__':
    main()
