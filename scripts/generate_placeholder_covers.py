#!/usr/bin/env python3
"""Generate deterministic, clearly editorial SVG covers for posts without real images.

A post's filename is its seed: the same post always receives the same cover.
Generated files live in media/placeholders/ and are safe to regenerate.
"""
from pathlib import Path
import hashlib
import math
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "media" / "placeholders"
# Strict monochrome: only black, white and neutral grays.
PALETTES = [
    ("#ffffff", "#050505", "#777777"),
    ("#050505", "#ffffff", "#aaaaaa"),
    ("#d8d8d8", "#080808", "#ffffff"),
    ("#ffffff", "#222222", "#999999"),
    ("#111111", "#eeeeee", "#666666"),
    ("#eeeeee", "#000000", "#bbbbbb"),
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
    if kind == 0:  # oversized concentric record grooves
        cx, cy = w*(.22+rand()*.56), h*(.2+rand()*.6)
        for i in range(34):
            r = 18 + i * (max(w,h)*.026)
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{fg if i%4 else accent}" stroke-width="{1+rand()*5:.1f}"/>')
    elif kind == 1:  # irregular waveform field
        n=35+int(rand()*55); bw=w/n
        for i in range(n):
            bh=12+h*(.12+rand()*.76)
            y=h*.5-bh*.5+(rand()-.5)*h*.18
            out.append(f'<rect x="{i*bw:.1f}" y="{y:.1f}" width="{bw*.55:.1f}" height="{bh:.1f}" fill="{fg if i%5 else accent}"/>')
    elif kind == 2:  # torn geometric paper strips
        for _ in range(9+int(rand()*12)):
            sw=w*(.12+rand()*.42); sh=h*(.035+rand()*.16)
            x=rand()*(w-sw); y=rand()*h
            out.append(f'<path d="M{x:.1f},{y:.1f} l{sw*.18:.1f},{-sh*.18:.1f} l{sw*.82:.1f},{sh*.2:.1f} l{-sw*.12:.1f},{sh:.1f} l{-sw*.88:.1f},{-sh*.12:.1f} Z" fill="{fg if rand()<.7 else accent}"/>')
    elif kind == 3:  # radial burst
        cx,cy=w*(.25+rand()*.5),h*(.25+rand()*.5)
        for i in range(72):
            a=math.tau*i/72; r1=25+rand()*90; r2=max(w,h)*(.28+rand()*.42)
            x1,y1=cx+math.cos(a)*r1,cy+math.sin(a)*r1
            x2,y2=cx+math.cos(a)*r2,cy+math.sin(a)*r2
            out.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{fg if i%4 else accent}" stroke-width="{1+rand()*5:.1f}"/>')
    elif kind == 4:  # topographic contour lines
        for j in range(24):
            y=h*(j/24); amp=h*(.04+rand()*.24); phase=rand()*math.tau; freq=1+rand()*4
            pts=[]
            for i in range(81):
                x=w*i/80; yy=y+math.sin(i/80*freq*math.tau+phase)*amp+math.sin(i/80*13+phase)*amp*.13
                pts.append(f'{x:.1f},{yy:.1f}')
            out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{fg if j%5 else accent}" stroke-width="{1+rand()*3:.1f}"/>')
    elif kind == 5:  # cut-paper circles and discs
        for _ in range(28):
            r=12+rand()*h*.25; x=rand()*w; y=rand()*h
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fg if rand()<.6 else accent}" opacity="{.55+rand()*.45:.2f}"/>')
    elif kind == 6:  # dense halftone dots
        step=18+rand()*22; r=2+rand()*5
        for y in range(-10,int(h+step),int(step)):
            for x in range(-10,int(w+step),int(step)):
                rr=r*(.25+rand()*1.8)
                if rand()<.82: out.append(f'<circle cx="{x+rand()*step*.3:.1f}" cy="{y+rand()*step*.3:.1f}" r="{rr:.1f}" fill="{fg if rand()<.75 else accent}"/>')
    elif kind == 7:  # brutalist checker blocks
        cols,rows=18,10; cw,ch=w/cols,h/rows
        for y in range(rows):
            for x in range(cols):
                if rand()<(.25 if (x+y)%2 else .72):
                    out.append(f'<rect x="{x*cw:.1f}" y="{y*ch:.1f}" width="{cw*rand():.1f}" height="{ch*rand():.1f}" fill="{fg if rand()<.72 else accent}"/>')
    elif kind == 8:  # diagonal engraving
        for i in range(-int(h),int(w),12+int(rand()*10)):
            out.append(f'<path d="M{i},0 L{i-h},{h}" stroke="{fg if rand()<.8 else accent}" stroke-width="{1+rand()*4:.1f}"/>')
    elif kind == 9:  # eccentric spirals
        for _ in range(5+int(rand()*7)):
            cx,cy=rand()*w,rand()*h; pts=[]
            turns=2+rand()*7
            for i in range(220):
                t=i/219; a=t*turns*math.tau; r=5+t*(30+rand()*0 if i==0 else 0)+t*max(w,h)*.22
                pts.append(f'{cx+math.cos(a)*r:.1f},{cy+math.sin(a)*r:.1f}')
            out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{fg if rand()<.8 else accent}" stroke-width="{1+rand()*4:.1f}"/>')
    elif kind == 10:  # bold arcs and cropped circles
        for _ in range(20):
            cx,cy=rand()*w,rand()*h; r=30+rand()*h*.7
            out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{fg if rand()<.8 else accent}" stroke-width="{5+rand()*30:.1f}"/>')
    else:  # abstract sound pressure / equalizer blocks
        cols=24; cw=w/cols
        for x in range(cols):
            for y in range(8):
                if rand()<(.2+rand()*.45):
                    ww=cw*(.25+rand()*.7); hh=h*(.04+rand()*.17)
                    out.append(f'<rect x="{x*cw:.1f}" y="{y*h/8+rand()*h/16:.1f}" width="{ww:.1f}" height="{hh:.1f}" fill="{fg if rand()<.8 else accent}"/>')
    return "".join(out)

def cover(slug, title):
    w,h=1200,630
    seed=hash32(slug); rand=Random32(seed)
    bg,fg,accent=PALETTES[seed % len(PALETTES)]
    kind=hash32(slug+"::visual-language") % 12
    art=art_for(kind,rand,w,h,fg,accent)
    ident="c"+format(seed,"x")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Abstract monochrome graphic">
<defs><filter id="{ident}g"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="{seed%97}"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .45"/></filter><clipPath id="{ident}v"><rect width="{w}" height="{h}"/></clipPath></defs>
<rect width="{w}" height="{h}" fill="{bg}"/><g clip-path="url(#{ident}v)">{art}</g>
<rect width="{w}" height="{h}" filter="url(#{ident}g)" opacity=".10"/>
</svg>'''

def frontmatter(path):
    raw=path.read_text(encoding="utf-8")
    match=re.match(r"\A---\s*\n(.*?)\n---(?:\s*\n|\Z)",raw,re.S)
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
