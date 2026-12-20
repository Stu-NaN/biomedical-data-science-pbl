const fs = require('node:fs');
const path = require('node:path');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,ImageRun,Header,Footer,PageNumber,HeadingLevel,AlignmentType,BorderStyle,WidthType,ShadingType} = require('docx');
const input=process.argv[2], render=process.argv[3], output=process.argv[4];
if(!input||!render||!output) throw new Error('Usage: node build_materials.cjs INPUT_DIR RENDER_DIR OUTPUT_DIR');
const dark='202A34',teal='008C82',muted='69727D';
function runs(text,options={}) {return text.split(/(\*\*.*?\*\*|`[^`]+`)/g).filter(Boolean).map(t=>new TextRun({text:t.replace(/^\*\*|\*\*$/g,'').replace(/^`|`$/g,''),font:t.startsWith('`')?'Consolas':'Microsoft YaHei',bold:t.startsWith('**'),...options}));}
function para(text,options={}) {return new Paragraph({children:runs(text),spacing:{after:110,line:320},...options});}
const styles={default:{document:{run:{font:'Microsoft YaHei',size:23,color:dark},paragraph:{spacing:{after:100,line:320}}}},paragraphStyles:[{id:'Heading1',name:'Heading 1',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:'Microsoft YaHei',size:36,bold:true,color:dark},paragraph:{spacing:{before:200,after:180},outlineLevel:0,keepNext:true}},{id:'Heading2',name:'Heading 2',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:'Microsoft YaHei',size:28,bold:true,color:teal},paragraph:{spacing:{before:230,after:130},outlineLevel:1,keepNext:true}},{id:'Heading3',name:'Heading 3',basedOn:'Normal',next:'Normal',quickFormat:true,run:{font:'Microsoft YaHei',size:24,bold:true,color:dark},paragraph:{spacing:{before:160,after:90},outlineLevel:2,keepNext:true}}]};
const page={size:{width:11906,height:16838},margin:{top:1050,bottom:1050,left:1134,right:1134,header:460,footer:460}};
function makeDoc(children,title) {return new Document({creator:'南铂山',title,description:'基于现有归档结果重设计，教学数字已明确标注。',styles,sections:[{properties:{page},headers:{default:new Header({children:[new Paragraph({children:[new TextRun({text:title,font:'Microsoft YaHei',size:17,color:muted})],alignment:AlignmentType.RIGHT})]})},footers:{default:new Footer({children:[new Paragraph({alignment:AlignmentType.CENTER,children:[new TextRun({children:[PageNumber.CURRENT],size:18,color:muted})]})]})},children}]});}
function mdChildren(md) {
 const lines=md.replace(/^\uFEFF/,'').split(/\r?\n/), result=[];let inCode=false,code=[];
 for(let i=0;i<lines.length;i++){
  const l=lines[i];if(l.startsWith('```')){if(inCode){for(const c of code)result.push(para(c,{spacing:{after:0,line:250},children:[new TextRun({text:c,font:'Consolas',size:19,color:dark})],shading:{fill:'EEF1F4',type:ShadingType.CLEAR}}));code=[];}inCode=!inCode;continue;}
  if(inCode){code.push(l);continue;}if(!l.trim()||l==='---')continue;
  if(l.startsWith('|')){
   const rows=[];while(i<lines.length&&lines[i].startsWith('|')){let row=lines[i].slice(1,-1).split('|').map(x=>x.trim());if(!row.every(x=>/^[-: ]+$/.test(x)))rows.push(row);i++;}i--;
   const n=rows[0].length,total=9638,widths=Array.from({length:n},(_,j)=>j===n-1?total-Math.floor(total/n)*(n-1):Math.floor(total/n));
   result.push(new Table({width:{size:total,type:WidthType.DXA},columnWidths:widths,rows:rows.map((r,k)=>new TableRow({tableHeader:k===0,cantSplit:true,children:r.map((c,j)=>new TableCell({width:{size:widths[j],type:WidthType.DXA},shading:{fill:k===0?'ECF5F2':'FFFFFF',type:ShadingType.CLEAR},margins:{top:95,bottom:95,left:100,right:100},borders:{top:{style:BorderStyle.SINGLE,size:3,color:'DEE3E6'},bottom:{style:BorderStyle.SINGLE,size:3,color:'DEE3E6'},left:{style:BorderStyle.NIL},right:{style:BorderStyle.NIL}},children:[para(c,{children:runs(c,{size:20,bold:k===0}),spacing:{after:0,line:270}})]}))}))}));result.push(para(''));continue;
  }
  if(l.startsWith('### ')){result.push(para(l.slice(4),{heading:HeadingLevel.HEADING_3}));continue;}
  if(l.startsWith('## ')){result.push(para(l.slice(3),{heading:HeadingLevel.HEADING_2}));continue;}
  if(l.startsWith('# ')){result.push(para(l.slice(2),{heading:HeadingLevel.HEADING_1}));continue;}
  result.push(para(l));
 }
 return result;
}
async function main(){
 fs.mkdirSync(output,{recursive:true});
 const notes=JSON.parse(fs.readFileSync(path.join(input,'notes.json'),'utf8'));
 const children=[];
 for(let i=0;i<notes.length;i++){
  const n=notes[i];children.push(para(String(i+1).padStart(2,'0')+'  '+n.title,{heading:HeadingLevel.HEADING_1,pageBreakBefore:i>0}));
  if(i===0)children.push(para('12 页口语稿 · 约 10 分钟编排 · 尚未真人计时',{children:[new TextRun({text:'12 页口语稿 · 约 10 分钟编排 · 尚未真人计时',size:20,color:muted})]}));
  const im=fs.readFileSync(path.join(render,'slide-'+String(i+1).padStart(2,'0')+'.png'));
  children.push(new Paragraph({children:[new ImageRun({type:'png',data:im,transformation:{width:620,height:348.75}})],spacing:{before:80,after:230}}));
  children.push(para('照读正文',{children:[new TextRun({text:'照读正文',bold:true,size:22,color:teal})]}));
  children.push(para(n.body,{children:runs(n.body,{size:28}),spacing:{line:390,after:180}}));
  children.push(para('自己记住即可 · '+n.hint,{children:[new TextRun({text:'自己记住即可 · '+n.hint,size:20,color:muted})]}));
 }
 await fs.promises.writeFile(path.join(output,'科研重设计版_逐页口语稿.docx'),await Packer.toBuffer(makeDoc(children,'相似参照与异常排序 · 逐页口语稿')));
 const md=fs.readFileSync(path.join(input,'研究问题与答辩读懂手册.md'),'utf8');
 await fs.promises.writeFile(path.join(output,'研究问题与答辩读懂手册.docx'),await Packer.toBuffer(makeDoc(mdChildren(md),'研究问题、公式与答辩读懂手册')));
 console.log('Created 12-page illustrated script and explanation handbook.');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
