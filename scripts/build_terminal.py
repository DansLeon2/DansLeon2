"""Editable profile terminal in desktop and mobile layouts. Standard library only."""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parents[1] / 'assets'

def text(x, y, value, size=17, color='#B1BAC4', **attrs):
    attributes = ' '.join(f'{k.replace("_", "-")}="{escape(str(v), quote=True)}"' for k, v in attrs.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attributes}>{escape(value)}</text>'

def frame(width, height, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
      '<title id="title">Leon D. Anny / profile.yml</title>'
      '<desc id="desc">DansLeon2. Software Engineering Student, Cuenca, Ecuador. Full-stack, software architecture, research and hardware interests.</desc>'
      f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="10" fill="#0D1117" stroke="#30363D" stroke-width="2"/>'
      f'<path d="M1 38H{width-1}" stroke="#30363D"/>'
      '<circle cx="19" cy="20" r="3" fill="#6E7681"/><circle cx="32" cy="20" r="3" fill="#B1BAC4"/><circle cx="45" cy="20" r="3" fill="#F0F6FC"/>'
      '<g font-family="ui-monospace,DejaVu Sans Mono,Consolas,monospace">'
      + text(width-20,24,'profile.yml',12,text_anchor='end')+body+'</g></svg>\n')

body = text(28,75,'$ whoami',17,'#F0F6FC')
body += '<rect x="24" y="96" width="204" height="177" rx="6" fill="#111824" stroke="#30363D"/>'
body += '<g fill="none" stroke-width="2"><circle cx="126" cy="178" r="32" stroke="#6E7681"/><ellipse cx="126" cy="178" rx="70" ry="17" transform="rotate(-20 126 178)" stroke="#B1BAC4"/></g>'
body += '<g fill="#B1BAC4"><rect x="53" y="123" width="2" height="2"/><rect x="197" y="146" width="2" height="2"/><rect x="67" y="230" width="2" height="2"/></g>'
body += text(43,254,'ORBIT / ECUADOR',11,'#6E7681')
for i,(key,value) in enumerate([('name','Leon D. Anny'),('github','DansLeon2'),('location','Cuenca, Ecuador'),('role','Software Engineering Student'),('quest','build useful things')]):
    y=116+i*36
    body += text(258,y,f'{i+1:02}',13,'#6E7681')+text(293,y,key+':',16,'#F0F6FC')+text(402,y,value,17)
(ROOT/'06_terminal_profile.svg').write_text(frame(840,300,body),encoding='utf-8',newline='\n')

body=text(22,76,'$ whoami',16,'#F0F6FC')+text(22,112,'Leon D. Anny',23,'#F0F6FC')
for key,value,y in [('github','@DansLeon2',151),('base','Cuenca, Ecuador',181),('role','Software Engineering',211),('','Student',235),('quest','build useful things',276)]:
    body+=text(22,y,key+':' if key else '',13,'#6E7681')+text(94,y,value,14)
(ROOT/'06_terminal_profile_mobile.svg').write_text(frame(360,306,body),encoding='utf-8',newline='\n')
print('Generated editable desktop and mobile terminals.')
