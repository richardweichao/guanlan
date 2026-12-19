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



MANIFEST={
  "tools11.zip": [8161797, "488f5c0cfb64bc1c59477c0d1001cb5f84baf856fc66136c1559fdc063b9e7ce"],
  "catalog-01.zip": [
    19328231,
    "fb43e4037185a5215bd2c84058055c27492edd86deae89090185e46fd9d45048"
  ],
  "catalog-02.zip": [
    19208372,
    "ce9fb09fbe7f44219e444a2ffc0ca0c4ee834684654392ca47a27f33cd15864c"
  ],
  "catalog-03.zip": [
    19690682,
    "7abe6881c79bfdf7137b24bb81457e0078f39b5b688f04172b98a2f15b24560d"
  ],
  "catalog-04.zip": [
    5592445,
    "c29ae6883f55a71cdbaef7226c5676ce711a7066d1f8adef895895704464728b"
  ],
  "interface-01.zip": [
    15702390,
    "22642bae8e859ff6833db13f0dacbe7f0d94e628f34a555e03f70c2bf9f4b129"
  ],
  "interface-02.zip": [
    5130635,
    "ed3b53bd5bba12ff00fda25e9d3d151fc10dd86359619239bed32c324ce759b4"
  ],
  "network-01.zip": [
    19803530,
    "b5b578f710870a00558e48a4363ccae44fd102ae4bfb27c1f299fb9904c82e28"
  ],
  "network-02.zip": [
    19893517,
    "a834826a077564d273d47e08c69039719bbf983f81b4f78401145b05d81e707d"
  ],
  "network-03.zip": [
    19866142,
    "d3e62ab8fbe11e4dbc7920e8c753e0e106a0fc3d15e846bf7646e726d7946250"
  ],
  "network-04.zip": [
    19951610,
    "4eb41ee67ad95aa88ca3488115e08ed981d199bb5d4a3a3754bf32a8f5533208"
  ],
  "network-05.zip": [
    14436706,
    "7a53c33399d4412e82e192fd1654bf1424448c4efc157ba507f95fd97feffe5f"
  ],
  "network-06.zip": [
    11352000,
    "f8917371a82fea02856ee7542e8f98f1661f4e07165fc1b43808d42fbefcd542"
  ],
  "reader.zip": [
    21028464,
    "2965d6067fb3f528b30f68970293c58fc992b4f1aa850c2ad943e019ea262624"
  ]
}

def unpack(name, dest, allowed, replace=()):
    # Every input is pinned. Do not materialize arbitrary names, links or hidden files.
    import hashlib, shutil, stat
    path = ROOT/name
    size, sha=MANIFEST[name]
    require(path.stat().st_size==size and hashlib.sha256(path.read_bytes()).hexdigest()==sha, name+' integrity')
    with ZipFile(path) as archive:
        seen=set()
        for entry in archive.infolist():
            n=entry.filename
            p=Path(n)
            require(n and n not in seen and not p.is_absolute() and not any(part.startswith('.') for part in p.parts) and '\\' not in n, n)
            require(p.parts[0] in allowed and not stat.S_ISLNK(entry.external_attr>>16),n)
            require(not re.search(r'thesis-liang|private|\.sqlite|abstract-\d|/extracts/',n,re.I),n)
            require(entry.file_size<=32_000_000,n)
            seen.add(n)
            target=dest/p
            require(not target.exists() or n in replace, n+' duplicate')
            if entry.is_dir():
                target.mkdir(exist_ok=True,parents=True)
                continue
            target.parent.mkdir(exist_ok=True,parents=True)
            with archive.open(entry) as src, target.open('wb') as dst:
                shutil.copyfileobj(src,dst)
def main():
    OUTPUT.mkdir(exist_ok=True)
    require(not any(OUTPUT.iterdir()),'Use an empty output folder')
    study=OUTPUT/'study'
    unpack('reader.zip',study,('index.html','shelf-audit.html','press','editions','reader','fulltext','CREDITS.txt'))
    updated=['atlas-main.css', 'atlas-main.js', 'atlas.html', 'index.html', 'net/query.js', 'press/folio-lung.js', 'room.css', 'room.js', 'static-api.js']
    for name in sorted(MANIFEST):
        prefix=name.split('-')[0]
        if prefix=='reader.zip':continue
        if name=='tools11.zip':
            with ZipFile(ROOT/name) as package:
                titles=[p for p in package.namelist() if re.fullmatch(r'press/ql/(catalog|t-[a-f0-9]{24})\.bin',p)]
                require(len(titles)==66 and set(package.namelist())==set(titles+updated), 'Research tools package')
            unpack(name,OUTPUT,{Path(f).parts[0] for f in updated},set(updated))
            continue
        allowed={'catalog':('map',),'network':('net',),'interface':('index.html','art','geometry','room.css','room.js','static-api.js','net','atlas-main.js','atlas-main.css','atlas.html','press','study','map','CREDITS.txt','legacy.js','LICENSES.txt')}[prefix]
        unpack(name,OUTPUT,allowed,{'study/index.html','study/press/morning.js','study/press/account-reading.js','study/press/personal-pdfs.js','study/press/reading-desk.js'})
    cat=next((study/'press').glob('catalogue-*.js')).read_text(encoding='utf-8')
    samples=json.loads(cat.split('=',1)[1].strip().rstrip(';'))['samples']
    editions=compile_issues(ROOT.glob('????-??-??.json'),samples)
    for directory in (OUTPUT,study):
        (directory/'morning.json').write_text(json.dumps(editions,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    room=OUTPUT/'index.html'
    room.write_text(room.read_text().replace('<script src="./room.js">','<script src="./legacy.js"></script><script src="./room.js">'))
    study_index=study/'index.html'
    study_index.write_text(study_index.read_text().replace('<script src="../static-api.js">','<script src="../legacy.js"></script><script src="../static-api.js">'))
    for asset in ('index.html','room.js','room.css','legacy.js','static-api.js','atlas.html','atlas-main.js','geometry/lungs.bin','map/catalog.js','net/query.js','net/uids.bin','study/press/morning.js','study/v1.js'):
        require((OUTPUT/asset).stat().st_size>0, asset)
    require('V1.1' in room.read_text() and room.read_text().count('./legacy.js')==1,'Reader release')
    require(len(list((OUTPUT/'press/ql').glob('*.bin')))==66,'Incomplete search index')
    require(not (OUTPUT/'press/map-set.bin').exists(),'Unexpected project data')
    require(len(list((study/'fulltext').glob('*.pdf')))==4,'Unexpected full text')
    require(len(list((OUTPUT/'map').glob('library-*.js')))==101,'Incomplete catalogue')
    (OUTPUT/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    print('Editions:',len(editions['issues']),'Latest:',editions['issues'][0]['date'])
    print('Full site verified, bytes:',sum(p.stat().st_size for p in OUTPUT.rglob('*') if p.is_file()))
if __name__=='__main__':
    main()
