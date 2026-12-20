"""Rebuild the editable scientific deck using the user's installed ppt-master skill.

The checked-in SVG files are the editable, authoritative page sources.
"""
import argparse,os,subprocess,sys
from pathlib import Path
from finalize_pptx import finalize

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--ppt-master-root',type=Path,default=Path(os.environ.get('PPT_MASTER_ROOT',str(Path.home()/'.codex/skills/ppt-master'))))
    parser.add_argument('--font-dir',type=Path,default=Path('C:/Windows/Fonts'))
    args=parser.parse_args()
    source=ROOT/'talk/scientific-redesign'
    output=ROOT/'talk/相似参照与异常排序_科研重设计版.pptx'
    scripts=args.ppt_master_root/'scripts'
    if not (scripts/'svg_to_pptx.py').is_file():
        parser.error('ppt-master is required for authoring. Set --ppt-master-root to its installed directory.')
    env=dict(os.environ,PYTHONUTF8='1')
    commands=[['svg_quality_checker.py',str(source),'--stage','final'],['total_md_split.py',str(source)],['finalize_svg.py',str(source)],['svg_to_pptx.py',str(source),'-o',str(output),'-t','none']]
    for command in commands:
        subprocess.run([sys.executable,str(scripts/command[0]),*command[1:]],env=env,check=True)
    finalize(output,source,ROOT/'talk/逐页讲稿与答辩.md',args.font_dir)
    print(output)

if __name__=='__main__':
    main()
