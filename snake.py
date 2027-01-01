"""Build a self-contained, looping project map for GitHub's image renderer."""
from html import escape
from math import ceil, pi
from pathlib import Path
import sys

COLORS = ["#ffae70", "#be9aff", "#67caff", "#ff85ab", "#ffda72"]


def labels(name):
    if len(name) <= 19:
        return [name]
    cuts = [i+1 for i, c in enumerate(name) if c in "-_" and 0 < i < len(name)-1]
    split = min(cuts, key=lambda i: abs(i-len(name)/2), default=18)
    return [name[:split], *labels(name[split:])]


def draw(names):
    count = len(names)
    if not count:
        raise ValueError("Empty project list")
    rows = ceil(count / 5)
    height = 102 + rows * 106
    # Lead-in leaves room for the tail. Each turn is a semicircle.
    path = "M65 119H108"
    length = 43
    stops = []
    for i in range(count):
        row, col = divmod(i, 5)
        x, y = 108 + 196 * (4-col if row % 2 else col), 119 + row * 106
        if col:
            path += f"H{x}"
            length += 196
        elif row:
            path += f"A53 53 0 0 {row%2} {x} {y}"
            length += 53*pi
        stops.append((x, y, length))
    end = -34 if row % 2 else 1034
    path += f"H{end}"
    length += abs(x-end)
    duration = length / 157 + 2.4
    def pct(d):
        return round(100*d/(157*duration), 4)
    css = []
    elements = []
    def txt(x,y,value,size=15,fill="#e5eefb",anchor="middle",weight=600):
        elements.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{escape(value)}</text>')
    def timed(key, frames):
        css.append(f'@keyframes {key}{{{frames}}}.{key}{{animation:{key} {duration:.4f}s linear infinite}}')
    for i,(x,y,d) in enumerate(stops):
        name = names[i]
        color = COLORS[(i*3 + i//5) % 5]
        t = pct(d-6)
        timed(f'food{i}',f'0%,{t}%{{opacity:1}}{t+.45}%,96%{{opacity:0}}99%,100%{{opacity:1}}')
        elements.append(f'<rect x="{x-88}" y="{y-22}" width="176" height="92" rx="13" fill="#111f34" stroke="#22344c"/>')
        elements.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#355169"/><g class="food{i}"><rect x="{x-11}" y="{y-11}" width="22" height="22" rx="6" fill="{color}" opacity=".14"/><rect x="{x-7}" y="{y-7}" width="14" height="14" rx="4" fill="{color}"/><rect x="{x-4}" y="{y-4}" width="5" height="4" rx="1" fill="white" opacity=".65"/></g>')
        lines=labels(name)
        for j,line in enumerate(lines):
            txt(x,y+46+(j-(len(lines)-1)/2)*17,line,min(16, int(260/max(1,len(line)))))
        elements.append(f'<rect x="{705+i*255/count:.2f}" y="43" width="{max(1,255/count-3):.2f}" height="10" rx="2" fill="#263954"/>')
        timed(f'bar{i}',f'0%,{t}%{{opacity:0}}{t+.4}%,96%{{opacity:1}}99%,100%{{opacity:0}}')
        elements.append(f'<rect class="bar{i}" x="{705+i*255/count:.2f}" y="43" width="{max(1,255/count-3):.2f}" height="10" rx="2" fill="#52eec0" opacity="0"/>')
    elements.append(f'<path d="{path}" stroke="#455875" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 13" fill="none" opacity=".42"/>')
    for i in range(9,-1,-1):
        delay = i*14
        start = delay/(157*duration)
        finish = (length+delay)/(157*duration)
        motion = f'<animateMotion path="{path}" rotate="auto" dur="{duration:.4f}s" repeatCount="indefinite" calcMode="linear" keyTimes="0;{start:.7f};{finish:.7f};1" keyPoints="0;0;1;1"/>'
        if not i:
            motion = motion.replace("0;0.0000000;", "0;").replace('0;0;1;1','0;1;1')
        r = 9-i*.48
        shape = f'<circle r="{r}" fill="rgb({93-i*7},{246-i*12},{193-i*5})"/>'
        if not i:
            shape = '<rect x="-13" y="-13" width="28" height="26" rx="10" fill="#66ffd1"/><circle cx="5" cy="-6" r="3" fill="#071427"/><circle cx="5" cy="6" r="3" fill="#071427"/>'
        if i > 3:
            t = pct(stops[min(count-1, (i-4)*2)][2])
            timed(f'tail{i}', f'0%,{t}%{{opacity:0}}{t+1}%,100%{{opacity:1}}')
            shape = f'<g class="tail{i}">{shape}</g>'
        elements.append(f'<g class="snake">{motion}{shape}</g>')
    elements.append('<path d="M31 53h13V39h14v14h12" stroke="#5cf3c2" fill="none" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
    txt(88,56,"Project Snake",25,"#f1f7ff","start",750)
    txt(682,54,f"{count} PROJECTS",15,"#9eb7d2","end",700)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img">
<title>Project Snake · {count} public projects</title>
<desc>{escape(', '.join(names))}</desc>
<style>text{{font-family:Arial,sans-serif}}
{chr(10).join(css)}
@media(prefers-reduced-motion:reduce){{.snake{{display:none}} *{{animation:none!important}}}}</style>
<rect width="1000" height="{height}" rx="22" fill="#091526"/>
{chr(10).join(elements)}
</svg>
"""


if __name__ == "__main__":
    projects = [s.strip() for s in sys.stdin if s.strip()]
    Path(sys.argv[1]).write_text(draw(projects), encoding="utf-8")
