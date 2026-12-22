from pathlib import Path
import json,re,base64
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement as X
from docx.oxml.ns import qn
p=Path(__file__).resolve().parent; path=p.parent/'问题驱动版'; notes=json.loads((p/'materials/notes.json').read_text(encoding='utf8'))
ink='202A34';teal='007A72'; muted='526774';blue='266994'; orange='A75131'
def run(par,t,size=12,color=ink,bold=False,mono=False):
 r=par.add_run(t); r.font.name='Consolas' if mono else 'Microsoft YaHei';r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Microsoft YaHei');r.font.size=Pt(size);r.font.bold=bold;r.font.color.rgb=RGBColor.from_string(color);return r
def fmt(par,line,after=0,before=0):
 x=par.paragraph_format;x.line_spacing=Pt(line);x.space_after=Pt(after);x.space_before=Pt(before);return par
def wr(t,size=12,col=ink,bold=False,line=21,after=6,before=0,mono=False,kind=None):
 a=fmt(doc.add_paragraph(style=kind),line,after,before);run(a,t,size,col,bold,mono);return a
def init(title):
 global doc
 doc=Document();doc.settings.element.find(qn('w:zoom')).set(qn('w:percent'),'100');s=doc.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=s.right_margin=Cm(2);s.top_margin=Cm(1.98);s.bottom_margin=Cm(1.9);s.header_distance=s.footer_distance=Cm(.83);doc.core_properties.author='南铂山';doc.core_properties.title=title
 h=fmt(s.header.paragraphs[0],15);run(h,'医学图像异常排序     /     '+title,9,muted);h.alignment=Align.RIGHT
 f=fmt(s.footer.paragraphs[0],15);f.alignment=Align.CENTER;run(f,'南铂山     ·     ',9,muted);el=X('w:fldSimple');el.set(qn('w:instr'),'PAGE');f._p.append(el)
def heading(num,t,start=False):
 a=wr(num+'   '+t,18,ink,True,31,8,kind='Heading 1');a.paragraph_format.page_break_before=start

def sub(t):wr(t,13,teal,True,23,3,7,kind='Heading 2')
def code(t):
 a=wr(t,11,blue,True,20,2,0,True);el=X('w:shd');el.set(qn('w:fill'),'F0F5F8');el.set(qn('w:val'),'clear');a._p.get_or_add_pPr().insert_element_before(el,'w:spacing','w:ind','w:jc')
def paragraphs(t):
 pts=[m.end() for m in re.finditer('[。？！]',t)];idx=min(pts,key=lambda x:abs(x-len(t)*.48));return [t[:idx],t[idx:]]
qa='''你做的到底是什么创新？|研究的是已有模型生成误差图后，怎样把误差合成异常分数。我固定模型和全库均值，比较两套逐位置权重，补上随机参照、空间压缩对照和反例。贡献是把这项选择做成可检验的比较，不主张首创网络或算法。
怎么证明问题不是编出来的？|CheXpert 种子 0 有 62,500 个跨类配对，原始和全库评分分别排反 14,697 和 13,475 对。只看参照类评估片，预估波动较大的组实测波动平均也更大。这两项观察支持研究动机，不能确定每次排反的原因。
标准差小，为什么权重大？|权重等于 1 除以标准差加上极小量的和。相同偏差除以更小的数，贡献的绝对值更大。若波动本来就大，偏差在总分里的分量会小一些。标准差估得过小也可能放大噪声。
余弦相似度选出的是病情相似的人吗？|它比较两个特征向量的方向。向量已单位化，点积就是余弦相似度。ResNet-50 只负责检索，外观接近不代表病情相同。模型也可能按视野、亮度或设备特征找到相似图。
为什么均值也不换成近邻的？|这是控制变量。两组都减同一份全库逐格均值，才方便看分母的影响。近邻均值是否更好，需要单独加对照。这里的分数也不能解释成患病概率。
代码到底改了哪里？|把 maps.std(axis=0) 换成 nn.std(axis=0)。前者跨全部 512 张，后者只跨选中的 32 张。两边都得到 2 × 56 × 56 个标准差。负偏差保留，所以会抵消一部分正偏差。
分组后波动不同，不是必然的吗？|用来分组的是 32 张训练近邻的标准差。拿来验算的是评估图自身的重建误差。两组估计值有差异是必然的，两组实测值是否也有差异需要另算。这个检查没有直接证明近邻估计更准确。
AUROC 和准确率有什么区别？|AUROC 看所有跨类别配对中谁排得更靠前，平手给半分。准确率要先定一个判别阈值，再数判对的图占多少。AUROC 高也不保证前 50 张里有更多异常图。
提升 1.12 是什么意思？|七项任务先各自平均七次训练，再对七项等权平均。近邻为 85.91%，全库为 84.79%，相差 1.12 个百分点。这个差值不等于多检出 1.12% 的患者。
为什么偏偏取 32 张？|沿用既有设置，本轮没有从 16、32、64 中挑最高分。16 张为 85.90%，32 张为 85.91%，非常接近。32 张不是已证明的最优数量。随机对照每张查询只无放回抽一次。
为什么要看前 50 张？|50 是为了把复核名额具体化，取 500 张的前 10%。这是一项事后模拟，既不是医院规定，也没拿来挑模型。七次复用同一批片，平均多 1.71 张不代表每次都能多看到两张。
OCT 结果矛盾吗？|不矛盾。956 张主分析中，近邻比全库高 1.06 个百分点，比原始低 0.19 个百分点。去掉与训练同码的 264 张后，692 张上的近邻减原始为 −0.47 个百分点，区间跨零。样本和比较对象都要说全。
怎样核验 AI 帮忙写的代码？|先按相同任务、种子和实际运行配对，再把每对图手工定义的计分与独立 AUROC 函数对照。旧汇总有 12 组原始基线混配，最大差约 0.517 个百分点。清理前，近邻减原始的平均差由 1.7969 变为 1.7924 个百分点，49 组胜负不变。
这件事能直接用于医院吗？|现阶段只能说明这些归档任务中的排序结果。已有评估集在开发时看过，分组码也未必等于同一患者。下一步要按患者划分，锁定评分规则和名额，到外部中心按真实样本构成检验。'''
qa=[k.split('|') for k in qa.splitlines()];assert len(qa)==14
short={1:'一张异常片和一张参照片，我们希望模型把异常片排在前面。但它打分看的是重建图像特征有多难。难重建，就一定有异常吗？',2:'我查了自己之前的胸片实验。把一张异常图和一张参照类图配成一对，六万多对里，直接按误差排，有一万四千多对排反了。即使用全库的波动调整过，也还有一万三千多对排反。',5:'我想试试换一把尺子。同一个位置，在相似图里如果一向很稳定，多出一点误差就更值得注意。我固定原模型和平均误差，只把计算标准差的参照，从全部五百一十二张，换成外观最像的三十二张。',9:'检验时，异常图排在参照类图前面就算排对。衡量整体排序的 AUROC，在七项任务上平均提高了一点一二个百分点。',11:'整体排序更好，不代表排在最前面的异常片一定更多。为此我又用五百张胸片做了事后模拟。只看前五十张，七次训练平均下来，全库法排进四十五点二九张异常图，近邻法是四十七张。',14:'不过，视网膜断层图上，原始评分仍然更好。所以我的贡献是验证了一种评分思路，也找到了它的局限。是否能改善实际复核，还需要在独立数据上验证。谢谢大家。'}
init('逐页口语稿 · 问题驱动版')
for i,n in enumerate(notes,1):
 heading(f'{i:02}',n['title'],i>1);wr('计划时间   '+n['time']+'     /     14 页共 9 分 25 秒，未真人计时',10,muted,False,18,7)
 a=doc.add_paragraph();a.paragraph_format.space_after=Pt(6);a.alignment=Align.CENTER;a.add_run().add_picture(str(p/'render'/f'slide-{i:02}.png'),width=Cm(16.65))
 sub('照着念');
 for t in paragraphs(n['body']):wr(t,13.5,ink,False,23,6)
 wr('备忘，不读    '+n['hint'],10.5,muted,False,17,4,4);wr('老师可能问    '+qa[i-1][0],10.5,blue,True,17,1);wr(qa[i-1][1],10.5,muted,False,17,1)
doc.save(path/'逐页口语稿_含投影片.docx');init('两分钟主题介绍')
heading('','重建误差大，就该排在前面吗？');wr('两分钟主题介绍   /   只翻第 1、2、5、9、11、14 页。加粗提示不读。',11,muted,False,20,8)
for k,b in short.items():
 sub(f'第 {k} 页    {notes[k-1]["title"]}');wr(b,12.5,ink,False,21,6)
doc.save(path/'两分钟主题介绍.docx');init('答辩手册 · 从研究问题到复算')
heading('01','老师问“这个问题真实吗”，怎么回答？');wr('我做的是评分规则的验证。模型不变，只把估计波动的参照从全部 512 张换成最像的 32 张。七项任务的平均排序都比全库法好，但在 OCT 上没有超过原始评分。',13,blue,True,23,7)
for i in [1,0,6,3]:sub(qa[i][0]);wr(qa[i][1]);
sub('什么结果会让你放弃这个想法？');wr('如果近邻法相对全库的平均差值为零或负数，我就没有证据支持“平均排序更好”。如果它与随机抽 32 张的结果相近，挑相似图的必要性也会减弱。即使胜过全库，若不及原始分数，也没有理由直接替换原方法。')
sub('三个不能混淆的数字');wr('512 张是每次运行抽出的训练参照。250 张是胸片任务中用来评估的参照类图，另外 250 张是异常评估图。两组评估图并不参与训练参照库的构建。其他任务对参照类的定义可能不同。')
heading('02','从误差图到最终分数',True);wr('按 PPT 第 4–6 页顺序讲。既有重建模型提供误差表，冻结的 ResNet-50 提供检索特征。这次只重新计算评分。',12,blue,True)
sub('第一步　先找参照，再拿对应的误差图');code('idx = np.argsort(-(q @ bank.T))[:32]');code('nn = maps[idx]');wr('np 是 NumPy 的别名。q 有 2,048 个特征值，bank 有 512 行，每行表示一张图。T 交换行和列，@ 做乘法。单位向量的点积表示方向有多像。argsort 返回排序后的编号，加负号让高分排前，[:32] 留前 32 个。nn 是自取的变量名。')
sub('第二步　固定分子，只换分母');code('mu = maps.mean(axis=0)');code('sd = nn.std(axis=0) + 1e-4');wr('maps.shape 是 (512, 2, 56, 56)。它表示 512 张、2 个视图、56 行、56 列。nn 的第一维变成 32。shape 是查看尺寸的属性，不加括号。std() 和 mean() 是计算方法，需要括号。')
wr('axis=0 沿图片方向统计。可以想成针穿过同一格，只取每张表里那个位置的数。mu 和 sd 都保留两个视图的 56 × 56 个位置。求方差时除以 32，开方得到标准差，再加 0.0001 防止除以零。')
sub('第三步　对整张图求平均');code('score = ((x_map - mu) / sd).mean()');wr('减均值得有正负号的偏差，除以标准差加小量，相当于乘以权重 1 / (σ + 0.0001)。.mean() 平均全部 6,272 格，负值可以抵消正值。.max() 只取最大值，可能突出局部高分，也更容易受个别噪声影响。本轮没有改成最大值。')
sub(qa[4][0]);wr(qa[4][1]);
heading('03','两项补充分析怎么做？',True);wr('只用 CheXpert 现有归档，没有增加训练。两项检查都是看过主结果后补做的描述，未用于选择近邻数量。',12,blue,True)
sub('第 7 页　为什么不直接比较 32 张和 512 张的标准差？');wr('训练库里算出来的波动不同，还不知道能否反映库外数据。于是只拿 250 张参照类评估图，对每个格子做下面三步。')
for t in ['1　每张评估图先各找 32 张训练近邻，用近邻在该格的标准差作为预估波动。','2　按预估值排序，前 125 张分到低组，其余分到高组。固定分组后，分别拿两组评估图自身的误差算标准差。下一格重新分组。','3　每组先平均两个视图的 6,272 个格子，再平均七次训练。低组 0.04267，高组 0.05246。分组值和验算值来自不同的图，但仍可能受到共同的图像特征影响。']:wr(t)
wr('结论只到“预估波动能区分部分实测差异”。这没有比较预测误差大小，也没有按设备或解剖结构分层，不能证明病因。',11,orange,True,19)
sub('第 11 页　只看前 50 张，为什么可以出现小数？');wr('每次把 500 张图分别按三种分数从高到低排好，拿出前 50 张，最后对照标签数异常图。检查了每次第 50 和第 51 名没有并列。')
code('原始    45   44   44   46   44   44   44     →  311 / 7 = 44.43');code('全库    46   46   44   46   45   45   45     →  317 / 7 = 45.29');code('近邻    47   48   46   48   46   47   47     →  329 / 7 = 47.00');wr('近邻比全库平均多 (329 − 317) ÷ 7 ≈ 1.71 张。每一次计数都是整数。七次重复使用这 500 张图，不能说多找到了 12 个独立患者。这里异常图占一半，换一批图可能不同。')
heading('04','老师追问结果时，先说比较对象',True)
for j in [7,8,9,11,12,13]:sub(qa[j][0]);wr(qa[j][1],11.5,ink,False,19,4)
sub('上台前亲手验算一次');wr('打开 chest_checks.csv 第 1 行数据。全库排反 13,475 对，近邻排反 13,107 对。差 368 对。368 ÷ 62,500 × 100 = 0.5888 个百分点。第 9 页胸片的 0.81 是 7 次平均，与这一次的 0.5888 不矛盾。',11,blue,True,19)
doc.save(path/'答辩手册_研究问题与代码.docx')
# Build from the standalone, offline prompter shell. No raw data or external URLs.
html=(p/'materials/prompt_template.html').read_text(encoding='utf8');data=[]
for k,n in enumerate(notes,1):
 data.append(dict(n=f'{k:02}',title=n['title'],time=n['time'],cue=n['hint'],para=paragraphs(n['body']),q=qa[k-1][0],a=qa[k-1][1],short=short.get(k,''),image='data:image/png;base64,'+base64.b64encode((p/'render'/f'slide-{k:02}.png').read_bytes()).decode()))
html=html.replace('DATA_PLACEHOLDER',json.dumps(data,ensure_ascii=False));(path/'离线提词与试讲.html').write_text(html,encoding='utf8');print('Created docs. Short talk length',sum(map(len,short.values())))
