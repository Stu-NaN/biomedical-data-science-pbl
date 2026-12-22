"""Apply the project's PPTX text sizing to the 14-page follow-up deck."""
import json,re
from collections import defaultdict,deque
from pathlib import Path
from PIL import ImageFont
from pptx import Presentation
from pptx.enum.text import MSO_AUTO_SIZE
from lxml import etree as ET

FONTS={'Microsoft YaHei':('msyh.ttc','msyhbd.ttc'),'Arial':('arial.ttf','arialbd.ttf'),'Consolas':('consola.ttf','consolab.ttf')}

def canonical(s):
    return re.sub(r'\s+',' ',s).strip()

def texts(shapes):
    for shape in shapes:
        if shape.shape_type==6:
            yield from texts(shape.shapes)
        elif shape.has_text_frame and shape.text.strip():
            yield shape

def finalize(deck,source,font_dir=Path('C:/Windows/Fonts')):
    ppt=Presentation(deck)
    svgs=sorted((source/'svg_output').glob('*.svg'))
    assert len(ppt.slides)==len(svgs)==14
    changed=0
    for slide,svg in zip(ppt.slides,svgs):
        available=defaultdict(deque)
        for text in ET.parse(str(svg)).findall('.//{*}text'):
            available[canonical(''.join(text.itertext()))].append(text)
        for shape in texts(slide.shapes):
            candidates=available[canonical(shape.text)]
            if not candidates:
                raise ValueError(f'No SVG source text for {shape.text!r}')
            text=candidates.popleft()
            attrs=dict(text.attrib)
            for prop in attrs.get('style','').split(';'):
                if ':' in prop:
                    k,v=prop.split(':',1)
                    attrs[k]=v
            family=attrs.get('font-family','Microsoft YaHei')
            size=float(attrs.get('font-size','24'))
            bold=attrs.get('font-weight')=='bold'
            font=ImageFont.truetype(str(font_dir/FONTS[family][int(bold)]),round(size))
            width=font.getlength(shape.text)+20
            anchor=attrs.get('text-anchor','start')
            x=float(attrs['x'])-(width/2 if anchor=='middle' else width if anchor=='end' else 0)
            shape.left=round(x*9525)
            shape.width=round(width*9525)
            shape.height=max(shape.height,round(size*1.5*9525))
            tf=shape.text_frame
            tf.auto_size=MSO_AUTO_SIZE.NONE
            tf.word_wrap=False
            tf._txBody.bodyPr.set('vertOverflow','overflow')
            tf._txBody.bodyPr.set('horzOverflow','overflow')
            changed+=1
    ppt.save(deck)
    print(f"Finalized {changed} editable text objects.")

p=Path(__file__).resolve().parent;root=p.parents[1];d=p.parent/'问题驱动版';deck=d/'医学图像异常排序_问题驱动版.pptx'
finalize(deck,p)
notes=json.loads((p/'materials/notes.json').read_text(encoding='utf8'));prs=Presentation(deck)
for slide,n in zip(prs.slides,notes):slide.notes_slide.notes_text_frame.text=n['body']+'\n\n【备忘，不念】'+n['time']+'　'+n['hint']
prs.save(deck)
