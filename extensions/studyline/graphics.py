"""Vector primitives in the reference coordinate system. No external assets."""
from html import escape
import json
from math import isfinite
from pathlib import Path
from code_as_video.assets import NAME, lesson_photo
from unicodedata import east_asian_width
from .illustrations import illustrations
from .pen import frame, arrow, stroke

TOKENS = json.loads(Path(__file__).with_name("design.json").read_text(encoding="utf-8"))
C, TYPE, WIDTH = TOKENS["colors"], TOKENS["type"], TOKENS["line"]
W, H = TOKENS["view"]
FONT = ", ".join(f["family"] for f in TOKENS["font"].values()) + ", Hiragino Sans, sans-serif"
FILL, PEN = TOKENS["fills"], TOKENS["pencil"]


def number(v, lo, hi):
    return type(v) in (int, float) and lo <= v <= hi and isfinite(v)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def label(value, n=26):
    require(isinstance(value, str) and 0 < len(value) <= n and value.strip() and value.replace("　"," ").isprintable()
            and "{{" not in value and "}}" not in value, "短い表示名を指定してください")
    return escape(value)


def text(x, y, name, size, color="ink", anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{C[color]}" font-weight="400" '
            f'font-family="{FONT}" text-anchor="{anchor}" stroke="none">{label(name)}</text>')


def length(value):
    return sum(1 if east_asian_width(s) in "WF" else .65 for s in value)


def heading(ch, start=None):
    num, title = ch
    require(type(num) is int and 1 <= num <= 99, "章番号は1〜99です")
    label(title, 22)
    palette = TOKENS["chapters"]
    key = palette[(num-1) % len(palette)]
    edge, fill = PEN[key], FILL[key]
    width = round(length(title)*TYPE["chapter"])
    motion = '' if start is None else f' style="--write:{start}s"'
    left = round((W-width-74)/2)
    return (f'<g class="chapter-mark" stroke-linecap="round" transform="translate({left} 0)"{motion}>'
            f'<g transform="translate(25 55)" fill="{fill}" stroke="{edge}" stroke-width="2.5">'
            f'<path d="M1-24C34-23 34 23 0 24C-33 24-32-24 1-24"/>'
            f'<path d="M-2-23C30-23 33 22 0 24C-33 22-29-22 1-23" fill="none" stroke-width="1.3"/></g>'
            + text(25,65,str(num),TYPE["number"] if num<10 else 23)
            + '<g class="chapter-title">'+text(67,67,title,TYPE["chapter"],anchor="start")+'</g>'
            + f'<g class="underline" fill="none" transform="translate(67 82)">'
              f'<path d="M0 0 Q{width*.38:.1f} 2 {width} -1" pathLength="1" stroke="{fill}" stroke-width="7"/>'
              f'<g stroke="{edge}" stroke-width="2.25">'+stroke(0,0,width,0)+'</g></g></g>')


def path(d):
    return f'<path d="{d}" pathLength="1"/>'


def picture(image, bounds):
    """Only the engine resolves a media key to a local file."""
    x, y, width, height = bounds
    require(number(x,0,W) and number(y,0,H) and number(width,1,W-x) and number(height,1,H-y),
            "素材の枠を画面内に配置してください")
    require(isinstance(image, dict), "画像は素材名で指定してください")
    if "asset" in image:
        key = image["asset"]
        require(set(image)=={"asset"} and NAME.fullmatch(key), "画像は素材名で指定してください")
        return ""
    src = image["src"]
    kind = image.get("_kind")
    require(lesson_photo(src), "画像の場所を確認してください")
    fit = "meet" if kind in ("icon","screen","document") else "slice"
    image_tag = (f'<image x="{x}" y="{y}" width="{width}" height="{height}" '
                 f'preserveAspectRatio="xMidYMid {fit}" href="{escape(src)}"/>')
    if kind!="photo" or min(x,y,W-x-width,H-y-height)<22 or min(width,height)<140:
        return image_tag
    half = round(min(69, width*.22))
    return (f'<g stroke="none">{rect(x-6,y-5,width+19,height+20,2,"shadow")}'
            f'<g stroke="{C["edge"]}" stroke-width="1.15">{rect(x-10,y-10,width+20,height+20,2,"mat")}</g>'
            + image_tag
            + f'<g class="tape" transform="translate({x+width/2} {y-7}) rotate(-3)" opacity=".85">'
              f'<path fill="{C["tape"]}" d="M{-half} -11H{half}l-2 6 2 4-2 6 1 6H{-half}l2-6-2-4 2-5Z"/></g></g>')


def rect(x, y, w, h, r=0, fill="none"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{C.get(fill,fill)}" pathLength="1"/>')


def radio():
    ticks = "".join(path(f"M{x} -34v{9 if (x+78)%24 == 0 else 5}") for x in range(-78, 82, 8))
    grille = "".join(path(f"M{x} 10v30") for x in range(-72, 18, 11))
    return (path("M-60-61 -21-114") + '<circle cx="-20" cy="-115" r="3"/>'
            + rect(-99,-62,198,124,13,FILL["blue"]) + rect(-82,-42,164,37,4,"mat")
            + f'<g stroke-width="1.7" stroke="{C["blue"]}">{ticks}</g>' + grille
            + f'<circle cx="31" cy="7" r="3.4" stroke="none" fill="{C["mint"]}"/>'
            + f'<circle cx="59" cy="24" r="19" fill="{FILL["gold"]}"/>' + path("M59 5V14 M-77 62v5h18v-5 M59 62v5h18v-5"))


def cup():
    return (f'<g fill="{FILL["gold"]}">' + path("M-83 55Q-9 58 72 55Q62 68 30 68H-42Q-73 68-83 55Z")
            + path("M44-12C98-32 91 25 32 27L38 16C69 12 75-11 44-2Z")
            + path("M-65-25H47Q50 33 10 47H-27Q-68 32-65-25Z") + '</g>'
            + f'<ellipse cx="-9" cy="-25" rx="56" ry="9" fill="{C["mat"]}"/>'
            + f'<ellipse cx="-9" cy="-23" rx="45" ry="5" fill="{C["coffee"]}" stroke="none"/>'
            + f'<path d="M-48-4q1 17 17 26" fill="none" stroke="{C["mat"]}" stroke-width="6" pathLength="1"/>'
            + path("M-32-46C-45-56-19-60-32-72 M-6-43C-19-56 7-60-6-76 M20-46C7-56 33-60 20-72"))


# Half extents include the outline. Text and wires are sized at placement time.
ICONS = {
    "screen": (92,69,rect(-90,-61,180,109,10,FILL["blue"]) + f'<g stroke-width="1.8">{rect(-82,-53,164,93,5,"face")}</g>'
               + path("M-19 48l-2 17 M19 48l2 17 M-42 65Q0 64 42 65")
               + f'<g stroke="{C["blue"]}" stroke-width="2" opacity=".42">{path("M-70-31l10-10 M-69-18l20-20")}</g>'),
    "phone": (64,124,rect(-60,-119,120,238,26,FILL["blue"]) + '<g stroke-width="1.8">' +
              rect(-48,-94,96,189,12,"face") + rect(-18,-109,36,7,3.5,"wire") + '</g>'),
    "cup": (97,82,cup()),
    "ticket": (51,62,f'<g fill="{FILL["gold"]}">'+path("M-47-56Q1-55 47-56L46 41 38 50 29 41 19 50 10 41 0 50 "
                           "-10 41 -19 50 -29 41 -38 50 -47 41Z")+'</g>'
               + '<path d="M-36-22H36" stroke-dasharray="5 5" stroke-width="1.6"/>'),
    "switch": (48,22,rect(-45,-19,90,38,7,"face") + path("M-45 8h90")),
    "radio": (103,120,radio()),
    "dial": (3,16,path("M0-14V14")),
    "waves": (60,53,path("M-17-13Q-32 0-17 13 M17-13Q32 0 17 13 M-29-25Q-53 0-29 25 "
                         "M29-25Q53 0 29 25 M-41-37Q-74 0-41 37 M41-37Q74 0 41 37")),
    "tower": (42,72,path("M-33 63 0-43 33 63 M-24 39 14 7H-14L24 39Z") + '<circle cy="-47" r="6"/>'),
    "server": (49,66,"".join(f'<path pathLength="1" d="M-45 {dy}l45-25 45 25-45 25Z" fill="{FILL["blue"]}"/>'
                              for dy in (37,0,-37))),
    "tick": (22,19,path("M-17 0Q-9 6-5 14Q2 0 17-14")),
    "cross": (22,22,path("M-16-16Q3 0 16 16 M16-16Q0-3-16 16")),
    "power": (25,25,path("M0-22V-2 M-10-15A19 19 0 1 0 10-15")),
    "mail": (40,30,rect(-38,-26,76,52,5,FILL["gold"])+path("M-36-24 0 4 36-24 M-36 24 -10-3 M36 24 10-3")),
    "books": (87,75,path("M-72 66V-41H-43V66 M-43 66V-62H-9V66 M-9 66V-29H17V66 "
                         "M17-37 44-44 73 59 46 66Z M-83 66H84 M-72-25H-43 M-43-42H-9 M-9 47H17 "
                         "M23-17 49-24 M39 42 66 35")),
    "clock": (53,53,'<circle r="49"/>'+path("M0-31V0L24 15 M-43 0h5 M43 0h-5 M0 43v-5 M0-43v5")),
    "paper": (40,52,path("M-36-48H11L36-23V48H-36Z M11-48V-23H36 M-20 28H20")),
    "printer": (85,74,rect(-81,-32,162,76,8,FILL["blue"])+rect(-48,-69,96,37,2,"mat")+
                rect(-48,18,96,50,1,"mat")+path("M-62 18H62 M-32 34H32 M-32 49H23 M47-11H60")),
    "dot": (9,9,'<circle r="6" fill="currentColor"/>')
}


ICONS.update(illustrations(C,FILL,path,rect))


def primitive(item, dx=0, dy=0):
    """Return a drawing after checking both its start position and any travel destination."""
    kind, x, y, *args = item
    require(number(x, 0, W) and number(y, 0, H), "座標が画面外です")
    if kind in ("wire","arrow","branch"):
        x2, y2, *rest = args
        require(number(x2,0,W) and number(y2,0,H) and (x,y)!=(x2,y2)
                and len(rest)<=1 and not (dx or dy), "経路の端点を確認してください")
        color = C[rest[0] if rest else "wire"]
        if kind=="arrow":
            require(y==y2 and abs(x2-x)>18, "矢印は水平にします")
        if kind=="branch":
            require((x2-x)**2+(y2-y)**2>18**2, "矢印が短すぎます")
        segment = arrow(x,y,x2,y2,kind!="wire")
        return f'<g fill="none" stroke="{color}" stroke-linecap="round" stroke-linejoin="round" stroke-width="{WIDTH["route"]}">{segment}</g>'
    if kind=="band":
        width, height, color = args
        require(number(width,12,W) and number(height,12,H) and color in FILL and color in PEN,
                "時間帯の長さ、高さ、色を確認してください")
        w,h,scale=width/2+4,height/2+4,1
        body=frame(width,height,PEN[color],FILL[color],2.35,x+y)
    elif kind in ("text","tag","hub","digits","ui"):
        value, color, *size = args
        size, = size or [TYPE["tag" if kind=="tag" else "topic"]]
        require(number(size,13,80 if kind=="ui" else 66), "文字サイズを確認してください")
        label(value)
        size = max(TYPE["min"], size)
        w,h = length(value)*size/2+2, size*.66
        body = ""
        if kind in ("tag","hub"):
            w += 11 if kind=="tag" else 17
            h = size*(.87 if kind=="tag" else 1.43)
            body = frame(w*2,h*2,PEN.get(color,C[color]),FILL.get(color,C["mat"]),
                         WIDTH["tag"] if kind=="tag" else 2.8, x+y)
        if kind=="ui":
            body = (f'<text y="{size*.36:.2f}" text-anchor="middle" fill="{C[color]}" stroke="none" '
                    f'font-family="Helvetica Neue, Hiragino Sans, sans-serif" font-size="{size}" '
                    f'font-weight="600">{label(value)}</text>')
        else:
            body += ('<g class="lettering">' + text(0,size*.348,value,size,
                     "ink" if kind in ("tag","hub") else color) + '</g>')
        scale = 1
    else:
        scale, color = args
        require(number(scale,.25,2.5), "図の大きさを確認してください")
        w,h,shape = ICONS[kind]
        stroke = 5.7 if kind in ("tick","cross") else WIDTH["icon"]
        outline = C["ink"] if kind in ("cup","ticket","radio","printer","screen","phone") else C[color]
        if kind=="ticket":
            stroke = WIDTH["icon"]/max(1,scale*.77)
        if kind=="paper":
            shape = f'<g fill="{FILL.get(color,C["mat"])}">{shape}</g>'
        body = (f'<g class="pen" stroke="{outline}" color="{C[color]}" stroke-width="{stroke}" '
                f'fill="none" stroke-linecap="round" stroke-linejoin="round">{shape}</g>')
    for xx,yy in ((x,y),(x+dx,y+dy)):
        require(w*scale <= xx <= W-w*scale and h*scale <= yy <= H-h*scale,
                f"「{kind}」の移動先か配置が画面をはみ出します")
    return f'<g transform="translate({x} {y}) scale({scale})">{body}</g>'
