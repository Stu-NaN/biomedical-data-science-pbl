"""Check revised manuscript, paired estimates, captioned figures and editable tables."""
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree as ET
import csv, re, json, zipfile, hashlib

B = Path(__file__).resolve().parents[1]
P = B/'paper/问题驱动版'
D = P/'相似参照与医学图像异常排序_南铂山.docx'

def load(name):
    with (B/name).open(encoding='utf-8-sig') as fp:
        return list(csv.DictReader(fp))

def check():
    if not __debug__: raise RuntimeError('Run without -O')
    ds=load('results/dataset_summary.csv'); runs=load('data/concordance.csv')
    extra=load('talk/problem-study/chest_checks.csv')
    summary=json.loads((B/'results/summary.json').read_text(encoding='utf8'))
    audit=load('data/image_audit.csv')
    assert len(runs)==49 and len(ds)==len(extra)==7
    assert sum(int(a['clean_n0'])+int(a['clean_n1']) for a in audit)==7261
    assert len(load('data/oct_replicates.csv'))==2000
    assert [int(a['seed']) for a in extra]==list(range(7))
    with zipfile.ZipFile(D) as z:
        assert z.testzip() is None
        tree=ET.fromstring(z.read('word/document.xml'))
        media={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
        graphs=[B/'figures'/(f+'.png') for f in ('forest','movement','controls','seeds','oct')]+[P/'chest_sd.png']
        assert len(media)==6 and all(hashlib.sha256(f.read_bytes()).hexdigest() in media for f in graphs)
    text=''.join(tree.itertext());assert tree.find('.//{*}oMath') is not None
    tables=[[[ ''.join(c.itertext()) for c in row.findall('{*}tc')] for row in tab.findall('{*}tr')] for tab in tree.findall('.//{*}tbl')]
    assert len(tables)==5 and [len(t) for t in tables]==[9,5,9,7,5]
    for a,t,out in zip(audit,ds,tables[0][1:-1]):
        assert a['dataset']==t['dataset']
        n0,n1=int(a['clean_n0']),int(a['clean_n1']);den=2*n0*n1
        assert [int(y.replace(',','')) for y in out[2:]]==[int(a['train']),int(a['n0'])+int(a['n1']),int(t['drop']),n0,n1]
        rows=[r for r in runs if r['dataset']==a['dataset']];assert len(rows)==7
        for name in ['raw','global','near32','random32','scalar32','near16','near64']:
            assert abs(mean(int(r['clean_'+name+'_wins2'])*100/den for r in rows)-float(t[name]))<1e-8
        if a['dataset']=='chexpert':
            for r,e in zip(rows,extra):
                assert r['seed']==e['seed']
                for name in ('raw','global','near32'):
                    assert int(e[name+'_ties'])==0 and 2*(62500-int(e[name+'_loss']))==int(r['clean_'+name+'_wins2'])
    chest=next(r for r in runs if r['dataset']=='chexpert' and r['seed']=='0')
    bad=int(extra[0]['global_loss']);good=250*250-bad
    assert (bad,good)==(13475,49025)
    fractions=[int(chest['changed_up2'])*50/bad,int(chest['changed_down2'])*50/good]
    removed={a['dataset']:int(a['n0'])+int(a['n1'])-int(a['clean_n0'])-int(a['clean_n1']) for a in audit}
    fractions.append(100*removed['aptos']/sum(removed.values()))
    fractions.extend(100*removed[a['dataset']]/(int(a['n0'])+int(a['n1'])) for a in audit if removed[a['dataset']])
    assert len(fractions)==6 and all(f'{v:.2f}%' in text for v in fractions)
    # The historical baseline differences were recorded BEFORE image cleaning.
    # Undo the correction only on that sample; never mix denominators.
    cross=load('data/crosscheck.csv')
    assert len(cross)==len(runs)==49
    n={a['dataset']:2*int(a['n0'])*int(a['n1']) for a in audit}
    before=[]; after=[]; changes=[]
    for row,checkrow in zip(runs,cross):
        assert (row['dataset'],row['seed'])==(checkrow['dataset'],checkrow['seed'])
        correction=float(checkrow['raw_vs_historical_reference'])
        changes.append(abs(correction))
        delta=100*(int(row['near32_wins2'])-int(row['raw_wins2']))/n[row['dataset']]
        after.append(delta); before.append(delta+correction)
        assert max(abs(float(checkrow[k])) for k in ('raw_vs_run_meta','G_vs_archive','R_vs_archive'))<1e-8
    assert sum(v>1e-8 for v in changes)==12 and round(max(changes),3)==0.517
    assert all((a>0)-(a<0)==(b>0)-(b<0) for a,b in zip(before,after))
    assert [round(mean(a),4) for a in (before,after)]==[1.7969,1.7924]
    assert all(f'{mean(a):.4f}' in text for a in (before,after))
    print('PASS | uncleaned sample, R32 minus raw: %.4f -> %.4f pp, 0/49 sign changes.'%(mean(before),mean(after)))
    for t,out in zip(ds+[summary['macro']],tables[2][1:]):
        for k,y in zip(('raw','global','near32','delta','vs_raw'),out[1:6]):
            assert round(float(t[k]),2)==float(y.replace('−','-'))
    for key,row in zip(('raw','global','near32','diff'),tables[4][1:]):
        counts=[int(e[key+'_top50']) if key!='diff' else int(e['near32_top50'])-int(e['global_top50']) for e in extra]
        assert [int(x) for x in row[1:-1]]==counts and float(row[-1])==round(mean(counts),2)
    for metric in ('low_sd','high_sd'):
        assert f'{mean(float(e[metric]) for e in extra):.4f}' in text
    assert f"{mean(int(e['higher_cells'])/int(e['cells']) for e in extra)*100:.1f}%" in text
    assert all(k in text for k in ['7,261','14,697','13,475','13,107','0.5888','1.71','84.79','85.91','低 0.47 个百分点','0.517','2,000'])
    body,ref=text.split('参考文献');assert set(re.findall(r'\[(\d+)\]',ref))=={str(i) for i in range(1,10)}
    assert set(num for group in re.findall(r'\[([0-9,]+)\]',body) for num in group.split(','))=={str(i) for i in range(1,10)}
    assert D.with_suffix('.pdf').read_bytes()[:4]==b'%PDF'
    print('PASS | 49 paired runs, 7 tasks, 21 chest comparisons, 5 tables, 6 matching figures, 9 numbered references.')
if __name__=='__main__':check()
