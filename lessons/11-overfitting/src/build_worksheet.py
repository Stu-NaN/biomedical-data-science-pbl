"""Typeset the reviewed worksheet prose and verified numeric tables into editable Word."""
import argparse
from pathlib import Path
import re

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BASE=Path(__file__).resolve().parents[1]
E=BASE/'outputs/reproduced'
NAVY='173C57'; TEAL='00756D'; INK='172A39'; GRAY='4C6070'; BORDER='D4E1E7'


def node(t, **at):
    e=OxmlElement('w:'+t)
    for k,v in at.items(): e.set(qn('w:'+k),str(v))
    return e


def font(run_or_style, name='Times New Roman', east='宋体', size=10.5, color=INK):
    f=run_or_style.font; f.name=name; f.size=Pt(size); f.color.rgb=RGBColor.from_string(color)
    rp=run_or_style.element.get_or_add_rPr(); rf=rp.find(qn('w:rFonts'))
    for k in ['asciiTheme','hAnsiTheme','eastAsiaTheme','csTheme']:
        rf.attrib.pop(qn('w:'+k),None)
    rf.set(qn('w:eastAsia'),east)


def clean(s):
    return s.replace('**','').replace('`','').strip()


def sections(path):
    result={}; current=None
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        match=re.match(r'^##\s+(Q[1-8]|摘要|材料与方法|小结|局限)(?!\d)',line.strip(),re.I)
        if match:
            current=match.group(1); result[current]=[]
        elif current and line.strip() and line.strip() not in ('---','```'):
            result[current].append(line.strip())
    missing=set(['摘要','材料与方法','小结','局限',*[f'Q{i}' for i in range(1,9)]])-result.keys()
    if missing: raise ValueError(f'Missing manuscript sections: {missing}')
    return result


def build(prose, out):
    source=sections(prose); d=Document(); sec=d.sections[0]
    sec.page_height=Inches(11.69); sec.page_width=Inches(8.27)
    sec.top_margin=Inches(.73); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.79); sec.right_margin=Inches(.79)
    sec.header_distance=Inches(.35); sec.footer_distance=Inches(.34); content=6.69
    props=d.core_properties; props.title='欠拟合与过拟合的识别'; props.subject='第11讲生物医学数据科学 PBL 工作单'; props.author=''; props.last_modified_by=''
    for name,east,size,color in [('Normal','宋体',11,INK),('Title','微软雅黑',23,NAVY),('Heading 1','微软雅黑',17,NAVY),
                                 ('Heading 2','微软雅黑',12,TEAL),('Caption','宋体',9.1,GRAY)]:
        s=d.styles[name]; font(s,east=east,size=size,color=color)
        pf=s.paragraph_format; pf.line_spacing=1.14; pf.space_after=Pt(5.5); pf.space_before=Pt(0)
        pf.widow_control=True
        if name != 'Normal': pf.keep_with_next=True
        if name.startswith('Heading'): pf.space_before=Pt(7)
        if name in ('Heading 1','Heading 2'): s.font.bold=True
        if name=='Title':
            for b in s.element.xpath('./w:pPr/w:pBdr/w:bottom'): b.set(qn('w:val'),'nil')
        if name=='Caption': s.font.italic=False; pf.keep_with_next=False
    head=sec.header.paragraphs[0]
    font(head.add_run('生物医学数据科学 PBL'), east='微软雅黑',size=8.8,color=TEAL)
    head.add_run('    '); font(head.add_run('第 11 讲    实验工作单'),east='微软雅黑',size=8.8,color=GRAY)
    pp=head._p.get_or_add_pPr(); b=node('pBdr'); b.append(node('bottom',val='single',sz='5',space='5',color=BORDER)); pp.append(b)
    foot=sec.footer.paragraphs[0]; foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    font(foot.add_run('第 '),size=8.6,color=GRAY); foot._p.append(node('fldSimple',instr='PAGE'))
    font(foot.add_run(' 页'),size=8.6,color=GRAY)

    def para(text,style=None):
        p=d.add_paragraph(style=style)
        text=clean(text)
        for i,part in enumerate(re.split(r'((?:预测|预期|结果|解释|判断|扩展|方法|划分|评估|证据|对照|边界)(?:[：:]))',text)):
            if part: p.add_run(part).bold=(i%2==1)
        return p
    def prosepart(key):
        for line in source[key]:
            line=re.sub(r'^(?:[-*]\s+|>\s*)','',line)
            if line: para(line)
    def heading(text,level=1): return d.add_heading(text,level=level)
    def page(): d.add_page_break()
    def img(name,text,width=6.60):
        p=d.add_paragraph(); p.paragraph_format.keep_with_next=True
        p.paragraph_format.space_before=Pt(4); p.paragraph_format.space_after=Pt(1)
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        s=p.add_run().add_picture(str(E/'figures'/f'{name}.png'),width=Inches(width))
        pr=s._inline.docPr; pr.set('descr',text)
        para(text,'Caption')
    def tab(title, cols, rows, sizes, nums=()):
        p=para(title,'Caption'); p.paragraph_format.keep_with_next=True; p.runs[0].bold=True
        p.paragraph_format.space_before=Pt(3); p.paragraph_format.space_after=Pt(3)
        t=d.add_table(rows=0,cols=len(cols)); t.autofit=False
        for c,w in zip(t.columns,sizes): c.width=Inches(content*w/sum(sizes))
        pr=t._tbl.tblPr; mar=node('tblCellMar');
        for j,w in [('top',44),('bottom',44),('start',90),('end',90)]: mar.append(node(j,w=w,type='dxa'))
        pr.append(mar); bord=node('tblBorders'); bord.append(node('bottom',val='single',sz='6',color=BORDER)); pr.append(bord)
        for i,row in enumerate([cols,*rows]):
            rr=t.add_row(); props=rr._tr.get_or_add_trPr(); props.append(node('cantSplit'))
            if i==0: props.append(node('tblHeader',val='true'))
            for j,(cell,v,w) in enumerate(zip(rr.cells,row,sizes)):
                cell.width=Inches(content*w/sum(sizes)); cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                tc=cell._tc.get_or_add_tcPr(); tc.append(node('shd',fill='E8F0F3' if i==0 else ('F6F9FA' if i%2==0 else 'FFFFFF')))
                p=cell.paragraphs[0]; pf=p.paragraph_format; pf.space_after=Pt(0); pf.line_spacing=1.10
                pf.keep_with_next=(i==0)
                if j in nums: p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
                rrn=p.add_run(str(v)); font(rrn,east='微软雅黑' if i==0 else '宋体',size=9.6,color=NAVY if i==0 else INK); rrn.bold=i==0
        gap=d.add_paragraph(); gap.paragraph_format.space_after=Pt(0); gap.paragraph_format.space_before=Pt(0); gap.paragraph_format.line_spacing=Pt(4)
        gap.add_run().font.size=Pt(3)
    def load(name): return pd.read_csv(E/f'{name}.csv')
    def f(x): return f'{x:.4f}'

    d.add_paragraph('欠拟合与过拟合的识别',style='Title')
    p=para('姓名：________________    小组：________________    日期：________________')
    for r in p.runs: font(r,size=9.5,color=GRAY)
    heading('摘要',2); prosepart('摘要')
    heading('材料与方法',2); prosepart('材料与方法')
    tab('资料来源与评价场景',["数据","实验","样本与角色"],[
        ('WDBC [1]','E1–E3','真实公开数据；569 条记录、30 个特征，恶性 212 条。398 训练（恶性 148）；171 固定验证（恶性 64）。'),
        ('null-omics','E4','180 × 1,000，独立随机标签；20 次置换，每次五折。'),
        ('repeated-patients','E5','模拟 100 位患者，每人 4 条记录；训练与验证各约 70% 和 30%，重复 10 次。'),
        ('随机分数与模拟中心','E6–E7','E6：80 条用于选优、400 条用于审计，100 轮；E7：400 训练、200 内部、200 模拟新中心。')],[1.45,.9,4.3])
    para('口径：AUC 衡量正负样本的排序概率，同分按半计；WDBC 恶性为正类。全课随机种子基数 1111。误差带、箱线及重复结果均用于描述波动，不作独立样本检验。','Caption')

    page(); heading('Q1  树越深，验证 AUC 不一定越高'); prosepart('Q1')
    img('fig1-tree-complexity','图 1  固定验证集上，树深从 2 增至不限时训练分数提高，验证分数回落。三个区域仅描述本实验。')
    a=load('E1-complexity')
    tab('表 1  E1-A：不同最大深度的 AUC 和准确率', ['最大深度','训练 AUC','验证 AUC','训练准确率','验证准确率'],
        [('不限' if z.depth=='unlimited' else z.depth,f(z.train_auc),f(z.validation_auc),f(z.train_accuracy),f(z.validation_accuracy)) for z in a.itertuples()], [1.10,1,1,1.13,1.13],(1,2,3,4))
    page(); heading('Q2  加入噪声后，训练满分掩盖了验证损失'); prosepart('Q2')
    a=load('E1-sample-features').groupby(['n','noise_features'])[['train_auc','validation_auc']].mean()
    tab('表 2  E1-B：每个设定 10 次重复的 AUC 均值', ['训练 n','训练\n原始 30','训练\n+300 噪声','验证\n原始 30','验证\n+300 噪声','验证差值\n原始 − 加噪'],
        [(n,f(a.loc[(n,0),'train_auc']),f(a.loc[(n,300),'train_auc']),f(a.loc[(n,0),'validation_auc']),f(a.loc[(n,300),'validation_auc']),f(a.loc[(n,0),'validation_auc']-a.loc[(n,300),'validation_auc'])) for n in [40,100,200,398]], [0.68,1,1,1,1,1.18],(0,1,2,3,4,5))
    img('fig2-learning-curves','图 2  逻辑回归验证 AUC（线：10 次均值；带：±1 个样本标准差，并非置信区间）。所有训练规模共用 171 条验证记录。')

    page(); heading('Q3  决策树对训练划分和个别记录更敏感'); prosepart('Q3')
    a=load('E2-cv').groupby('model').auc.agg(['mean','std','min','max'])
    tab('表 3  E2-A：每模型 25 个折分数，SD 为样本标准差', ['模型','均值','SD','最小值','最大值'],
        [(label,*[f(x) for x in a.loc[key]]) for key,label in [('tree','不限深度树'),('logistic','标准化 + 逻辑回归')]], [2.22,1,1,1,1],(1,2,3,4))
    img('fig3-fold-stability','图 3  每点为一个验证折。两模型使用同一批折；箱体为四分位距，中线为中位数，折间分数并非独立观测。')
    a=load('E2-case-deletion').sort_values(['mean_absolute_probability_change','removed_train_index'],ascending=[False,True]).head(3)
    tab('表 4  E2-B：概率变化最大的三次删除；并列按 0 起始训练索引升序', ['训练索引','平均绝对概率变化','重训验证 AUC','基线验证 AUC'],
        [(z.removed_train_index,f(z.mean_absolute_probability_change),f(z.validation_auc),f(z.baseline_auc)) for z in a.itertuples()], [1.1,1.8,1.5,1.5],(0,1,2,3))

    page(); heading('Q4  泄露是否成立，取决于 fit 看过什么'); prosepart('Q4')
    a=load('E3-scaling').set_index('scaler_fit'); b=load('E4-feature-selection').groupby('method').auc.mean(); c=load('E4-k5').groupby('method').auc.mean()
    tab('表 5  标准化与特征筛选的拟合范围对照', ['实验','错误 AUC','正确 AUC','错误流程提前看见什么'],
        [('E3 标准化',f(a.loc['all_X_leaky','auc']),f(a.loc['training_only','auc']),'171 条验证记录的特征分布；未使用验证标签。'),
         ('E4 筛选，k = 20',f(b['global_selection_leaky']),f(b['fold_pipeline']),'未来验证折的特征和标签。'),
         ('扩展，k = 5',f(c['global_selection_leaky']),f(c['fold_pipeline']),'同上。仅改变保留的特征数。')], [1.22,1,1,2.72],(1,2))
    img('fig4-screening-leakage','图 4  在无信号数据上，全局筛选均虚高；减小 k 后泄露差距缩小，但错误流程没有变正确。虚线为机会水平 0.5。')

    page(); heading('Q5  按行划分测到了对患者指纹的记忆'); prosepart('Q5')
    a=load('E5-patient-split').groupby('method')[['auc','overlap_patients']].mean()
    tab('表 6  E5：两种 70/30 划分，10 次平均', ['划分方法','验证 AUC','两侧共有患者数'],
        [(l,f(a.loc[k,'auc']),f'{a.loc[k,"overlap_patients"]:.1f}') for k,l in [('row_split_leaky','按行分层划分'),('group_split','按患者分组划分')]], [2,1,1.55],(1,2))
    heading('Q6  试得越多，越容易挑到一个假赢家'); prosepart('Q6')
    a=load('E6-repeated-selection').groupby('candidates')[['reused_holdout_auc','fresh_audit_auc']].mean()
    tab('表 7  E6：每个候选预算的平均 AUC，100 轮', ['候选数','被复用留出集','新数据审计'], [(k,f(row.iloc[0]),f(row.iloc[1])) for k,row in a.iterrows()],[1,1.5,1.5],(0,1,2))
    img('fig5-grouping-and-selection','图 5  a，每点为一次划分，横线为 10 次均值。b，两条曲线均为 100 轮均值，候选池在每轮内逐步扩充；灰虚线为 AUC 0.5。')

    page(); heading('Q7  模型学会的中心代理，在新中心反了过来'); prosepart('Q7')
    a=load('E7-domain-shift').pivot(index='model',columns='cohort',values='auc')
    tab('表 8  E7：同一训练集拟合的模型，在两批模拟数据上的 AUC', ['模型','内部验证（n = 200）','模拟新中心（n = 200）'],
        [(l,f(a.loc[k,'internal']),f(a.loc[k,'shifted_simulated_site'])) for k,l in [('both_markers','疾病指标 + 中心代理'),('biological_only','仅疾病指标')]], [1.65,1.45,1.70],(1,2))
    img('fig6-centre-shift','图 6  两个逻辑回归均只在原中心 400 条模拟记录上拟合。新中心只在生成机制中反转代理与标签的关系；图中不含真实外部验证数据。')
    heading('局限',2); prosepart('局限')

    page(); heading('Q8  设计：面向新患者的评估流程');
    img('fig7-new-patient-pipeline','图 7  新患者预测的拟定流程。开发域与锁定测试域患者互斥，箭头指向测试时只传入冻结的模型与规则，不反向调参。')
    prosepart('Q8')
    page(); heading('五个概念的回顾'); prosepart('小结')
    tab('表 9  概念与对应的实测证据', ['概念','怎样判断','这次的数字'],[
        ('泛化与数据角色','验证可用于选模型；独立测试不能参与选择。','E6：选 200 个候选，0.6750 vs 0.5001。'),
        ('欠拟合与过拟合','浅树两边都不理想；深树训练更好但验证回落。','E1-A：深度 1 为 0.9062 / 0.8673；不限为 1.0000 / 0.8924。'),
        ('过拟合的成因与征兆','噪声维度增加、样本偏少、对删一条记录敏感。','E1-B：n = 40 时噪声使验证 AUC 少 0.0309。'),
        ('信息泄露','验证标签、验证统计量或同一患者提前进入训练过程。','E5：按行平均重叠 74.9 位患者；按患者为 0。'),
        ('选择偏差与分布变化','复用留出集挑赢家与数据生成关系变化是两回事。','E7：带代理的模型从 0.9997 降至 0.0005。'),
    ], [1.22,3,2.55])
    heading('参考与复现',2)
    para('[1] Wolberg W, Street N, Mangasarian O. Breast Cancer Wisconsin (Diagnostic). UCI Machine Learning Repository. doi:10.24432/C5DW2B（CC BY 4.0）。','Caption')
    para('[2] Ambroise C, McLachlan GJ. Selection bias in gene extraction on the basis of microarray gene-expression data. Proc Natl Acad Sci USA. 2002;99:6562–6566. doi:10.1073/pnas.102102699.','Caption')
    para('[3] Varma S, Simon R. Bias in error estimation when using cross-validation for model selection. BMC Bioinformatics. 2006;7:91. doi:10.1186/1471-2105-7-91.','Caption')
    para('复现顺序：用 src/analyze.py 读原课程 ZIP 并重跑；用 src/make_figures.py 依据 CSV 绘图；用 src/build_worksheet.py 生成此工作单。精确版本、输入哈希、10 张实测 CSV 均可在本讲归档核对。')
    out.parent.mkdir(parents=True,exist_ok=True); d.save(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prose',type=Path,default=BASE/'homework/worksheet-text.md')
    p.add_argument('--output',type=Path,default=BASE/'homework/lesson11-overfitting-worksheet.docx')
    a=p.parse_args(); build(a.prose,a.output)
