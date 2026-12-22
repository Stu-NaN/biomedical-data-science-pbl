"""Post-hoc CheXpert checks. Run from the project root with the controlled archive.
Only aggregate outputs. The 7 fits reuse the same 500 evaluation images.
"""
import argparse, csv, os
from pathlib import Path
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:
    os.environ[key]='1'
import numpy as np
import subprocess, sys, json
ROOT=Path(__file__).resolve().parents[2]

def run(archive, out):
    with (ROOT/'data/concordance.csv').open(encoding='utf-8-sig') as f:
        runs=[r for r in csv.DictReader(f) if r['dataset']=='chexpert']
    assert [int(r['seed']) for r in runs]==list(range(7))
    with np.load(archive/'cache/imagenet_r50_gap/chexpert.npz',allow_pickle=False) as f:
        train,q=f['train'],f['test']
    with np.load(archive/'cache/chexpert.npz',allow_pickle=False) as f:
        y=f['test_labels'].astype(int)
    assert np.bincount(y).tolist()==[250,250] and len(q)==len(y)
    assert all(np.allclose(np.linalg.norm(x,axis=1),1,atol=1e-4) for x in (train,q))
    result=[]
    for s,r in enumerate(runs):
        with np.load(archive/'runs/chexpert'/r['run']/f'seed_{s}'/'scores.npz',allow_pickle=False) as f:
            assert np.array_equal(f['y'],y)
            x,maps,raw=f['test_maps'].astype('f'),f['pixtrain_maps'].astype('f'),f['test_score_mean']
        # Separate process avoids mixing NumPy and PyTorch OpenMP runtimes on Windows.
        cmd='import torch,json;print(json.dumps(torch.randperm(%d,generator=torch.Generator().manual_seed(%d))[:512].tolist()))'%(len(train),1000+s)
        ref=json.loads(subprocess.check_output([sys.executable,'-c',cmd],text=True))
        idx=np.argsort(-(q@train[ref].T),axis=1)[:,:32]
        local=np.stack([maps[j].std(axis=0) for j in idx])
        residual=x-maps.mean(axis=0)
        global_s=(residual/(maps.std(axis=0)+1e-4)).mean(axis=(1,2,3))
        near_s=(residual/(local+1e-4)).mean(axis=(1,2,3))
        row={'seed':s}
        for method,scores in [('raw',raw),('global',global_s),('near32',near_s)]:
            a,b=scores[y==1,None],scores[None,y==0]
            ties=int((a==b).sum()); losses=int((a<b).sum())
            assert int((a>b).sum())*2+ties==int(r[f'clean_{method}_wins2']), (method,s)
            row[method+'_loss']=losses; row[method+'_ties']=ties
            order=np.argsort(-scores,kind='stable')
            assert scores[order[49]]>scores[order[50]]
            row[method+'_top50']=int(y[order[:50]].sum())
        # At each grid position, split the 250 reference-class evaluation images by predicted SD.
        # Compare observed within-half SD of reconstruction error, averaging over positions.
        pred=local[y==0].reshape(250,-1); obs=x[y==0].reshape(250,-1)
        order=np.argsort(pred,axis=0,kind='stable')
        sorted_obs=np.take_along_axis(obs,order,axis=0).astype('d')
        low=sorted_obs[:125].std(axis=0); high=sorted_obs[125:].std(axis=0)
        row.update(low_sd=low.mean(),high_sd=high.mean(),higher_cells=int((high>low).sum()),cells=low.size)
        print(row,flush=True); result.append(row)
    with out.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=result[0],lineterminator='\n'); w.writeheader();w.writerows(result)
    print({k:np.mean([r[k] for r in result]) for k in result[0]})

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,default=Path(__file__).with_name('chest_checks.csv'));args=ap.parse_args();run(args.source,args.out)
