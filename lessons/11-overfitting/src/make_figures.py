"""Draw worksheet figures from the exported evidence tables (no fabricated points)."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
NAVY, TEAL, RUST, GRAY, INK = '#173C57', '#007F79', '#B35032', '#536779', '#172A39'
PALE, GRID = '#EDF4F5', '#DDE6E9'


def figures(data, out, font):
    out.mkdir(parents=True, exist_ok=True)
    if font:
        font_manager.fontManager.addfont(font)
        family = font_manager.FontProperties(fname=font).get_name()
    else:
        family = ['Microsoft YaHei', 'Noto Sans CJK SC', 'PingFang SC', 'DejaVu Sans']
    plt.rcParams.update({'font.family': family, 'font.size': 10, 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.edgecolor': '#B1C0C9', 'axes.labelcolor': INK,
                         'text.color': INK, 'xtick.color': GRAY, 'ytick.color': GRAY, 'axes.unicode_minus': False,
                         'legend.frameon': False, 'figure.facecolor': 'white'})

    def load(name): return pd.read_csv(data / f'{name}.csv')
    def axset(ax, yl='AUC', lim=None):
        ax.set_ylabel(yl)
        if lim: ax.set_ylim(*lim)
        ax.grid(axis='y', color=GRID, lw=.75, zorder=0)
        ax.set_axisbelow(True)
    def save(fig, name):
        fig.savefig(out / f'{name}.png', dpi=325, bbox_inches='tight', pad_inches=.08)
        plt.close(fig)
    def plot(ax, x, y, col, label, style='-', marker='o'):
        ax.plot(x, y, style, marker=marker, color=col, lw=1.9, ms=5, label=label, zorder=4)
    def chance(ax): ax.axhline(.5, color=GRAY, lw=.9, ls=(0,(3,4)), zorder=1)

    a = load('E1-complexity'); x = np.arange(len(a))
    f, ax = plt.subplots(figsize=(7.42, 2.55), layout='constrained')
    for lo, hi, text, col in [(-.5,.5,'偏浅',GRID),(.5,2.5,'较合适','#DFEFEB'),(2.5,5.5,'加深后验证回落','#F7EBE6')]:
        ax.axvspan(lo, hi, color=col, alpha=.58, zorder=0, lw=0)
        ax.text((lo+hi)/2,.852,text,ha='center',va='bottom',fontsize=9,color=GRAY)
    plot(ax,x,a.train_auc,NAVY,'训练','--','s'); plot(ax,x,a.validation_auc,TEAL,'验证')
    axset(ax,lim=(.845,1.022)); ax.set_xlim(-.45,5.45)
    ax.set_xticks(x, ['1','2','3','5','10','不限']); ax.set_xlabel('最大树深度')
    ax.legend(loc='center right',bbox_to_anchor=(.99,.57),ncols=2)
    save(f,'fig1-tree-complexity')

    a=load('E1-sample-features').groupby(['n','noise_features']).agg(
        tr=('train_auc','mean'),va=('validation_auc','mean'),sd=('validation_auc','std')).reset_index()
    f,ax=plt.subplots(figsize=(7.42,2.85),layout='constrained')
    for k, col, label, mark in [(0,TEAL,'原始 30 个特征','o'),(300,RUST,'原始 30 + 300 个噪声','D')]:
        b=a[a.noise_features == k]; n=b.n.to_numpy(); y=b.va.to_numpy(); sd=b.sd.to_numpy()
        ax.fill_between(n,y-sd,y+sd,color=col,alpha=.12,lw=0)
        plot(ax,n,y,col,label,marker=mark)
    axset(ax,'验证 AUC',(.93,1.002)); ax.set_xticks([40,100,200,398]); ax.set_xlabel('训练子集大小 n')
    ax.legend(loc='lower right',ncols=2); save(f,'fig2-learning-curves')

    a=load('E2-cv'); f,ax=plt.subplots(figsize=(7.42,2.38),layout='constrained')
    for i,(model,col,label) in enumerate([('tree',RUST,'不限深度树'),('logistic',TEAL,'标准化 + 逻辑回归')]):
        y=a.query('model == @model').auc.to_numpy()
        ax.boxplot(y,positions=[i],widths=.35,showfliers=False,patch_artist=True,
                   boxprops={'facecolor':col+'24','edgecolor':col},medianprops={'color':col,'linewidth':1.6},
                   whiskerprops={'color':col},capprops={'color':col})
        # A deterministic horizontal displacement makes tied fold scores visible.
        jitter=np.random.default_rng(1111+i).uniform(-.135,.135,size=len(y))
        ax.scatter(i+jitter,y,s=19,facecolor=col,edgecolor='white',linewidth=.45,alpha=.82,zorder=3)
    axset(ax,'折内验证 AUC',(.872,1.014)); ax.set_xticks([0,1],['不限深度树','标准化 + 逻辑回归'])
    save(f,'fig3-fold-stability')

    f,ax=plt.subplots(figsize=(7.42,2.54),layout='constrained')
    for i,(name,label) in enumerate([('E4-feature-selection','k = 20'),('E4-k5','k = 5')]):
        a=load(name); m=a.groupby('method').auc.mean(); ys=[m['fold_pipeline'],m['global_selection_leaky']]
        ax.plot(ys,[i,i],color=GRID,lw=3,zorder=1)
        for j,(v,c,s,t) in enumerate(zip(ys,[TEAL,RUST],['o','D'],['折内筛选','全局筛选'])):
            ax.scatter(v,i,color=c,marker=s,s=49,zorder=4,label=t if i==0 else None)
            ax.annotate(f'{v:.3f}',(v,i),xytext=(0,9),textcoords='offset points',ha='center',color=c)
    ax.axvline(.5,color=GRAY,lw=.9,ls=(0,(3,4))); ax.set_xlim(.42,.91); ax.set_ylim(1.40,-.43)
    ax.set_yticks([0,1],['保留 20 个','保留 5 个']); ax.set_xlabel('验证 AUC，20 次标签置换 × 五折均值')
    ax.legend(loc='lower center',bbox_to_anchor=(.51,-.035),ncols=2)
    save(f,'fig4-screening-leakage')

    f,(l,r)=plt.subplots(1,2,figsize=(7.42,2.62),layout='constrained',gridspec_kw={'width_ratios':[1,1.22]})
    a=load('E5-patient-split'); chance(l)
    for i,(method,label,col,marker) in enumerate([('row_split_leaky','按行',RUST,'D'),('group_split','按患者',TEAL,'o')]):
        y=a.query('method == @method').auc.to_numpy()
        l.scatter(i+np.linspace(-.09,.09,len(y)),y,marker=marker,s=22,facecolor=col,edgecolor='white',lw=.4,alpha=.65)
        l.hlines(y.mean(),i-.19,i+.19,color=col,lw=2.5)
    axset(l,lim=(.31,1.045)); l.set_xticks([0,1],['按行划分','按患者划分']); l.set_title('a   验证集的患者是否见过',loc='left',fontweight='bold')
    b=load('E6-repeated-selection').groupby('candidates').mean(numeric_only=True)
    chance(r); plot(r,b.index,b.reused_holdout_auc,RUST,'用于挑选的留出集','-','D')
    plot(r,b.index,b.fresh_audit_auc,TEAL,'未参与挑选的新数据','-','o')
    axset(r,lim=(.46,.715)); r.set_xscale('log'); r.set_xticks(b.index,b.index.astype(str)); r.minorticks_off()
    r.set_xlabel('候选数（对数刻度）'); r.set_title('b   搜索预算与选择偏差',loc='left',fontweight='bold'); r.legend(fontsize=8,loc='upper left')
    save(f,'fig5-grouping-and-selection')

    a=load('E7-domain-shift'); f,ax=plt.subplots(figsize=(7.42,2.65),layout='constrained'); chance(ax)
    for key,col,marker,lab in [('both_markers',RUST,'D','疾病指标 + 中心代理'),('biological_only',TEAL,'o','仅疾病指标')]:
        b=a.query('model == @key').set_index('cohort').auc
        y=b.loc[['internal','shifted_simulated_site']].to_numpy(); plot(ax,[0,1],y,col,lab,marker=marker)
        for j,v in enumerate(y):
            ax.annotate(f'{v:.4f}',(j,v),xytext=(8,0),textcoords='offset points',va='center',color=col,fontsize=9)
    ax.set_xticks([0,1],['内部验证','模拟新中心']); ax.set_xlim(-.17,1.26); axset(ax,lim=(-.045,1.10))
    ax.legend(loc='lower left',fontsize=9); save(f,'fig6-centre-shift')

    f,ax=plt.subplots(figsize=(7.65,3.11)); f.subplots_adjust(0,0,1,1); ax.set(xlim=(0,100),ylim=(0,48)); ax.axis('off')
    def box(x,y,w,h,title,body,accent):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.23,rounding_size=.85',fc=PALE,ec='#BBD1D6',lw=.8))
        ax.text(x+2,y+h-2.2,title,color=accent,va='top',fontweight='bold',fontsize=10.4)
        ax.text(x+2,y+h-6,body,va='top',fontsize=8.7,linespacing=1.3)
    def arrow(x1,y1,x2,y2):
        ax.annotate('',(x2,y2),(x1,y1),arrowprops={'arrowstyle':'-|>','lw':1.25,'color':GRAY,'shrinkA':1.7,'shrinkB':1.7})
    box(2,32,96,14,'01   按患者切分原始记录','在任何增强和拟合前分配 patient_id；同一患者的所有访问留在同一侧。',NAVY)
    box(2,9,58,17,'02   开发分支：按患者嵌套交叉验证','内层训练折：增强 → 预处理及筛选 → 拟合\n内层验证折：仅变换与预测；锁定选择规则后用开发集重训',TEAL)
    box(65,9,33,17,'03   锁定测试分支','不参加建模和调参；模型冻结后\n仅评估一次，并按患者汇总',RUST)
    arrow(31,32,31,26.5); arrow(82,32,82,26.5); arrow(60.4,17,64.7,17)
    ax.text(50,3.2,'主要报告患者级 AUC 与不确定性；保留校准与分中心结果用于诊断。',ha='center',fontsize=9,color=GRAY)
    save(f,'fig7-new-patient-pipeline')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path,default=BASE/'outputs/reproduced')
    p.add_argument('--output',type=Path,default=BASE/'outputs/reproduced/figures')
    p.add_argument('--font',help='Chinese font file (optional; e.g. Microsoft YaHei or Noto Sans CJK SC)')
    a=p.parse_args(); figures(a.evidence,a.output,a.font)
