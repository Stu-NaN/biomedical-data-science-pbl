"""Recheck the presentation using only aggregates. No source archive or network needed."""
import csv,json,statistics,xml.etree.ElementTree as ET,zipfile,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent; root=p.parents[1]; d=p.parent/'问题驱动版'
def load(f):
    with f.open(encoding='utf-8-sig') as src:return list(csv.DictReader(src))
r=load(p/'chest_checks.csv'); runs=[row for row in load(root/'data/concordance.csv') if row['dataset']=='chexpert']
assert len(r)==len(runs)==7
avg=lambda key:statistics.mean(float(x[key]) for x in r)
for i,(row,orig) in enumerate(zip(r,runs)):
    assert int(row['seed'])==int(orig['seed'])==i
    for m in ['raw','global','near32']:
        assert 2*(62500-int(row[m+'_loss']))-int(row[m+'_ties'])==int(orig['clean_'+m+'_wins2'])
        assert 0<=int(row[m+'_top50'])<=50
assert all(x['raw_ties']==x['global_ties']==x['near32_ties']=='0' for x in r)
assert int(r[0]['global_loss'])-int(r[0]['near32_loss'])==368 and (1596-860)/2==368
assert [round(avg(m+'_top50'),2) for m in ['raw','global','near32']]==[44.43,45.29,47]
assert round(avg('near32_top50')-avg('global_top50'),2)==1.71
assert [round(avg(x),4) for x in ['low_sd','high_sd']]==[0.0427,0.0525]
def slide(n):return ET.parse(next((p/'svg_output').glob(f'{n:02}_*.svg')))
def check(a,b): assert abs(float(a)-b)<0.02,(a,b)
for m in ['raw','global']:
    check(slide(2).findall(f".//{{*}}g[@id='{m}-errors']/{{*}}rect")[1].get('width'),611*int(r[0][m+'_loss'])/62500)
for key in ['low_sd','high_sd']:
    check(slide(7).find(f".//{{*}}g[@id='{key}']/{{*}}rect").get('width'),470*avg(key)/.06)
for m in ['raw','global','near32']:
    text=[t.text for t in slide(11).findall(f".//{{*}}g[@id='{m}']/{{*}}text")]
    assert text[1:-1]==[x[m+'_top50'] for x in r] and text[-1]==f"{avg(m+'_top50'):.2f}"
rows=load(root/'results/dataset_summary.csv'); stats=json.loads((root/'results/summary.json').read_text(encoding='utf-8-sig'))
for n,values in [(9,[309+132*float(x['delta']) for x in rows]),(10,[292+142*(stats['macro'][m]-83.5) for m in ['raw','global','random32','scalar32','near16','near32','near64']]),(12,[239+158*(float(rows[-1][m])-90) for m in ['raw','global','near32']])]:
    pts=slide(n).findall(".//{*}g[@id='chartArea']/{*}circle"); assert len(pts)==len(values)
    for pt,v in zip(pts,values):check(pt.get('cx'),v)
print('PASS: 21 AUROC counts; 21 top-50 counts; two observed SD means; 21 chart marks.')
notes=json.loads((p/'materials/notes.json').read_text(encoding='utf8'));assert len(notes)==14
ppt=d/'医学图像异常排序_问题驱动版.pptx'
if ppt.exists():
    with zipfile.ZipFile(ppt) as z:
        assert not z.testzip();assert not any(k.startswith('ppt/media/') for k in z.namelist()); count=0
        for i,n in enumerate(notes,1):
            s=ET.fromstring(z.read(f'ppt/slides/slide{i}.xml')); count+=len(s.findall('.//{*}txBody'))
            nt=ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'));assert n['body'] in ''.join(nt.itertext())
        print('PASS: 14 synchronized notes and',count,'text bodies')
script=d/'逐页口语稿_含投影片.docx'
if script.exists():
    with zipfile.ZipFile(script) as z:
        doc=''.join(ET.fromstring(z.read('word/document.xml')).itertext());assert all(n['body'] in doc for n in notes)
        images={hashlib.sha256(z.read(f)).hexdigest() for f in z.namelist() if f.startswith('word/media/')};assert len(images)==14
        for f in (p/'render').glob('slide-*.png'):assert hashlib.sha256(f.read_bytes()).hexdigest() in images
        print('PASS: 14 matching Word scripts and thumbnails')
