"""Style Platane's real contribution SVG without changing its data or keyframes."""
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)

def style(path: Path):
    tree = ET.parse(path)
    root = tree.getroot()
    css = root.find(f'{{{NS}}}style')
    head = next((e for e in root if e.get('class') == 's s0'), None)
    if css is None or head is None or '--cb:' not in css.text:
        raise ValueError('Unrecognized Platane SVG: original output is preserved.')
    shutil.copyfile(path, path.with_name('github-snake-platane.svg'))
    for element in list(root):
        if element.get('id') == 'space-background':
            root.remove(element)
    x,y,width,height = root.attrib['viewBox'].split()
    root.insert(0, ET.Element(f'{{{NS}}}rect', {'id':'space-background','x':x,'y':y,'width':width,'height':height,'rx':'8','fill':'#0D1117'}))
    css.text = re.sub(r'--cb:[^;}]+', '--cb:#30363D', css.text)
    css.text = re.sub(r'--ce:[^;}]+', '--ce:#111824', css.text)
    css.text = re.sub(r'--c0:[^;}]+', '--c0:#111824', css.text)
    css.text += '.s.s1,.s.s2,.s.s3{fill:#B1BAC4}'
    for element in root:
        if 'c' in element.get('class','').split():
            element.set('rx','0')
            element.set('ry','0')
    index = list(root).index(head)
    root.remove(head)
    group = ET.Element(f'{{{NS}}}g', {'class':head.attrib.pop('class'), 'id':'snake-head'})
    head.set('rx','2')
    head.set('ry','2')
    group.append(head)
    group.append(ET.Element(f'{{{NS}}}rect', {'x':'9','y':'4','width':'3','height':'3','fill':'#0D1117','id':'snake-eye'}))
    root.insert(index,group)
    title=ET.Element(f'{{{NS}}}title')
    title.text='Contribution Quest / DansLeon2 / real GitHub contribution data'
    root.insert(1,title)
    temporary=path.with_suffix('.tmp.svg')
    tree.write(temporary,encoding='unicode')
    temporary.replace(path)
    print('Styled real contribution SVG: visible grid, white head, silver tail and pixel eye. Native fallback retained.')

if __name__=='__main__':
    style(Path(sys.argv[1]))
