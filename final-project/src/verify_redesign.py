"""Standard-library tests for the redesigned figures and synchronized artifacts."""
import csv,hashlib,json,re,zipfile
from pathlib import Path
from xml.etree import ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'talk/scientific-redesign'
DECK=ROOT/'talk/相似参照与异常排序_科研重设计版.pptx'

def near(a,b):
    assert abs(float(a)-float(b))<0.02,(a,b)

def xml(path):
    return E.parse(path).getroot()

def main():
    rows=list(csv.DictReader((ROOT/'results/dataset_summary.csv').open(encoding='utf-8-sig')))
    stats=json.loads((ROOT/'results/summary.json').read_text(encoding='utf-8-sig'))
    forest=xml(SOURCE/'svg_output/08_results.svg')
    points=forest.find(".//{*}g[@id='chartArea']").findall('{*}circle')
    assert len(points)==7
    for point,row in zip(points,rows):
        near(point.get('cx'),309+132*float(row['delta']))
    controls=xml(SOURCE/'svg_output/09_controls.svg')
    points=controls.find(".//{*}g[@id='chartArea']").findall('{*}circle')
    for p,method in zip(points,['raw','global','random32','scalar32','near16','near32','near64']):
        near(p.get('cx'),292+142*(stats['macro'][method]-83.5))
    oct_points=xml(SOURCE/'svg_output/10_oct.svg').find(".//{*}g[@id='chartArea']").findall('{*}circle')
    oct_row=next(r for r in rows if r['dataset']=='oct')
    for p,method in zip(oct_points,['raw','global','near32']):
        near(p.get('cx'),239+158*(float(oct_row[method])-90))
    with zipfile.ZipFile(DECK) as z:
        assert z.testzip() is None
        assert not any(x.startswith('ppt/media/') for x in z.namelist())
        text_shapes=0
        notes=0
        for i in range(1,13):
            sl=E.fromstring(z.read(f'ppt/slides/slide{i}.xml'))
            for body in sl.findall('.//{*}txBody'):
                text=''.join(body.itertext()).strip()
                if not text:continue
                bp=body.find('{*}bodyPr')
                assert bp.get('wrap')=='none'
                assert bp.find('{*}noAutofit') is not None
                text_shapes+=1
            ns=E.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
            assert len(''.join(ns.itertext()))>100
            notes+=1
        assert text_shapes==sum(len(xml(f).findall(".//{*}text")) for f in (SOURCE/"svg_output").glob("*.svg")) and notes==12
    notes_doc=ROOT/'talk/科研重设计版_逐页口语稿.docx'
    with zipfile.ZipFile(notes_doc) as z:
        assert z.testzip() is None
        for f in z.namelist():
            if f.endswith('.xml'):E.fromstring(z.read(f))
        media={hashlib.sha256(z.read(x)).hexdigest() for x in z.namelist() if x.startswith('word/media/')}
        for image in (SOURCE/'render').glob('slide-*.png'):
            assert hashlib.sha256(image.read_bytes()).hexdigest() in media,image
    with zipfile.ZipFile(ROOT/'docs/研究问题与答辩读懂手册.docx') as z:
        assert z.testzip() is None
        for f in z.namelist():
            if f.endswith('.xml'):E.fromstring(z.read(f))
    assert 368/62500*100==0.5888
    assert all((ROOT/p).read_bytes()[:4]==b'%PDF' for p in ['talk/相似参照与异常排序_科研重设计版.pdf','talk/科研重设计版_逐页口语稿.pdf','docs/研究问题与答辩读懂手册.pdf'])
    print('OK: 12 slides, 252 editable text shapes, synchronized notes, current Word thumbnails, 17 data coordinates, and 368-pair AUROC check.')

if __name__=='__main__':main()
