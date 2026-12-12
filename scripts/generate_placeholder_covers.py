#!/usr/bin/env python3
"""Generate deterministic, clearly editorial SVG covers for posts without real images.

A post's filename is its seed: the same post always receives the same cover.
Generated files live in media/placeholders/ and are safe to regenerate.
"""
from pathlib import Path
import hashlib
import html
import math
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "media" / "placeholders"
PALETTES = [
    ("#a31313", "#0f0e0c", "#f4f1ea", "rgba(15,14,12,.55)", "#f4f1ea"),
    ("#0f0e0c", "#a31313", "#f4f1ea", "rgba(244,241,234,.4)", "#f4f1ea"),
    ("#f4f1ea", "#0f0e0c", "#a31313", "rgba(15,14,12,.4)", "#0f0e0c"),
    ("#0f0e0c", "#f4f1ea", "#a31313", "rgba(109,106,99,.55)", "#f4f1ea"),
]

def hash32(value):
    h = 0x811c9dc5
    for byte in value.encode("utf-8"):
        h ^= byte
        h = (h * 0x01000193) & 0xffffffff
    return h

class Random32:
    def __init__(self, seed): self.a = seed & 0xffffffff
    def __call__(self):
        self.a = (self.a + 0x6d2b79f5) & 0xffffffff
        t = self.a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xffffffff
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xffffffff)) & 0xffffffff
        t &= 0xffffffff
        return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296

def wrap(text, limit=24, max_lines=4):
    lines, line = [], ""
    for word in re.sub(r"\\s+", " ", str(text)).split():
        candidate = (line + " " + word).strip()
        if line and len(candidate) > limit:
            lines.append(line); line = word
        else: line = candidate
    if line: lines.append(line)
    return lines[:max_lines]

def jagged(rand, width, height, teeth=18):
    points = ["0,0", f"{width},0"]
    seg = width / teeth
    for i in range(teeth, -1, -1):
        x = i * seg + ((rand() - .5) * seg * .4 if 0 < i < teeth else 0)
        y = height if i % 2 == 0 else height * .45
        points.append(f"{x:.1f},{y:.1f}")
    return " ".join(points)

def art_for(kind, rand, w, h, fg, accent):
    out = []
    if kind == 0:  # concentric record grooves
        cx, cy = w*(.3+rand()*.4), h*(.32+rand()*.26)
        radius, count = math.hypot(w,h)*.55, 24+int(rand()*14)
        for i in range(1,count+1):
            dash = f' stroke-dasharray="{2+int(rand()*6)} {4+int(rand()*10)}"' if rand()<.3 else ""
            color = accent if rand()<.12 else fg
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius*i/count*(.85+rand()*.2):.1f}" fill="none" stroke="{color}" stroke-width="{.8+rand()*2.6:.1f}"{dash}/>')
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{6+rand()*10:.1f}" fill="{accent}"/>')
    elif kind == 1:  # waveform bars
        n=44+int(rand()*28); bw=w/n
        for i in range(n):
            env=math.sin(math.pi*i/n)**.7
            bh=max(4,h*.62*env*(.25+rand()*.95))
            out.append(f'<rect x="{i*bw+bw*.15:.1f}" y="{h*.8-bh:.1f}" width="{bw*.7:.1f}" height="{bh:.1f}" fill="{accent if rand()<.1 else fg}"/>')
    elif kind == 2:  # torn tape strips
        for _ in range(5+int(rand()*4)):
            sw=w*(.18+rand()*.3); sh=14+rand()*44
            x,y=rand()*(w-sw),rand()*h*.7
            pts=jagged(rand,sw,sh,6+int(rand()*5))
            out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({(rand()-.5)*14:.1f})"><polygon points="{pts}" fill="{accent if rand()<.5 else fg}" opacity=".92"/></g>')
    elif kind == 3:  # punch-card grid
        cols,rows=12+int(rand()*8),6+int(rand()*4); cw,ch=w/cols,h/rows
        for y in range(rows):
            for x in range(cols):
                r=rand(); xx,yy=x*cw,y*ch
                if r<.2:
                    out.append(f'<rect x="{xx:.1f}" y="{yy:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="{accent if rand()<.3 else fg}"/>')
                elif r<.4:
                    out.append(f'<circle cx="{(xx+cw/2):.1f}" cy="{(yy+ch/2):.1f}" r="{min(cw,ch)*.22:.1f}" fill="{fg}"/>')
                elif r<.5:
                    out.append(f'<rect x="{xx+cw*.18:.1f}" y="{yy+ch*.18:.1f}" width="{cw*.64:.1f}" height="{ch*.64:.1f}" fill="none" stroke="{fg}" stroke-width="2"/>')
    else:  # risograph bands
        n=14+int(rand()*10); bh=h/n
        for i in range(n):
            if rand()<.75:
                out.append(f'<rect y="{i*bh:.1f}" width="{w*(.5+rand()*.5):.1f}" height="{bh*(.4+rand()*.55):.1f}" fill="{accent if rand()<.18 else fg}"/>')
    return "".join(out)

def cover(slug, title):
    w,h=1200,630
    seed=hash32(slug); rand=Random32(seed)
    bg,fg,accent,faded,reveal=PALETTES[seed % len(PALETTES)]
    kind=hash32(slug+"::v") % 5
    art=art_for(kind,rand,w,h,fg,accent)
    number=re.search(r"\\d+",slug)
    number=number.group(0) if number else "000"
    lines=wrap(title or slug)
    fs=h*(.085 if len(lines)>2 else .11); tx=w*.06
    ty=h*(.36 if len(lines)>2 else .4); tear=h*.09
    ident="c"+format(seed,"x")
    tspans="".join(f'<tspan x="{tx:.1f}" dy="{0 if i==0 else fs*1.08:.1f}">{html.escape(line)}</tspan>' for i,line in enumerate(lines))
    stamp=""
    if rand()<.45:
        sw,sh=w*.22,h*.085
        stamp=f'<g transform="translate({w*.64:.1f} {h*.12:.1f}) rotate({rand()*16-8:.1f})"><rect width="{sw:.1f}" height="{sh:.1f}" fill="none" stroke="{accent}" stroke-width="3"/><text x="{sw/2:.1f}" y="{sh*.68:.1f}" text-anchor="middle" font-family="monospace" font-weight="700" font-size="{sh*.52:.1f}" letter-spacing="{sh*.06:.1f}" fill="{accent}">REFUSED</text></g>'
    return f\'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)} — item №{number}">
<defs><filter id="{ident}g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="{seed%97}"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .7"/></filter><clipPath id="{ident}v"><rect width="{w}" height="{h-tear:.1f}"/></clipPath></defs>
<rect width="{w}" height="{h}" fill="{bg}"/><g clip-path="url(#{ident}v)">{art}</g>{stamp}
<rect width="{w}" height="{h}" filter="url(#{ident}g)" opacity=".12"/>
<rect x="{tx:.1f}" y="{ty-fs*1.15:.1f}" width="{w*.05:.1f}" height="{fs*.14:.1f}" fill="{accent}"/>
<text x="{tx:.1f}" y="{ty:.1f}" font-family="Arial,sans-serif" font-weight="700" font-size="{fs:.1f}" letter-spacing="{fs*.01:.1f}" fill="{accent}">{tspans}</text>
<text x="{tx:.1f}" y="{h-tear-h*.39:.1f}" font-family="monospace" font-size="{h*.033:.1f}" fill="{faded}">A CATALOG OF REFUSAL — ITEM №{number}</text>
<polygon points="{jagged(rand,w,tear)}" transform="translate(0 {h-tear:.1f})" fill="{reveal}"/>
</svg>\'''

def frontmatter(path):
    raw=path.read_text(encoding="utf-8")
    match=re.match(r"\\A---\\s*\\n(.*?)\\n---(?:\\s*\\n|\\Z)",raw,re.S)
    if not match: return None
    data=yaml.safe_load(match.group(1)) or {}
    return data if isinstance(data,dict) else None

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    wanted=set(); generated=0
    posts=sorted((ROOT/"posts").rglob("*.md"))
    for post in posts:
        data=frontmatter(post)
        if data is None: continue
        images=data.get("images") or []
        if isinstance(images,str): images=[images]
        if images: continue
        name=post.stem
        target=OUT/(name+".svg")
        wanted.add(target.name)
        svg=cover(name,str(data.get("title") or name))
        if not target.exists() or target.read_text(encoding="utf-8") != svg:
            target.write_text(svg,encoding="utf-8")
            generated+=1
    removed=0
    for old in OUT.glob("*.svg"):
        if old.name not in wanted:
            old.unlink(); removed+=1
    print(f"Posts scanned: {len(posts)}; placeholders created/updated: {generated}; stale generated placeholders removed: {removed}; missing-image posts covered: {len(wanted)}")

if __name__=="__main__":
    main()
