"""Photo and layered SVG style for Code as Video."""
from html import escape
from pathlib import Path
from code_as_video.assets import lesson_photo

from .objects import C, SIZE, TOKENS, OBJECTS, group

EXAMPLES = {"ticket": "ticket"}
CSS = Path(__file__).with_name("studyart.css")
BG = {name: C[key] for name, key in zip(
    ("cream", "ink", "mint", "orange", "yellow", "lime", "dusk", "night"),
    ("paper", "ink", "sea", "fire", "sun", "lime", "dusk", "night"))}
EFFECTS = {"hold", "pop", "stamp", "rise", "fly", "flash", "appear"}


def cut(shot, phrases):
    return max(0, round(phrases[shot["at"]]["offset"] - .15, 3)) if shot["at"] else 0


def cue(layer, shot, phrases):
    index, fraction = layer[:2]
    if index == shot["at"] and not fraction:
        return cut(shot, phrases)
    p = phrases[index]
    return round(p["offset"] + fraction * p["duration"], 3)


def paint(layer, shot, phrases):
    _, _, kind, x, y, scale, value, motion, *rest = layer
    time = cue(layer, shot, phrases)
    rotation = rest[0] if rest else 0
    style = f"--t:{time}s"
    if motion == "fly":
        dx, dy, seconds = rest[1:]
        style += f";--dx:{dx / scale:.3f}px;--dy:{dy / scale:.3f}px;--flight:{seconds}s"
    drawing = OBJECTS[kind](value)
    return group(f'<g class="prop {motion}" style="{style}">{drawing}</g>', x, y, scale, rotation)


def guide(shot, phrases=None):
    """A stable chapter title and one short thought. A static proof shows the last thought."""
    if "chapter" not in shot:
        return ""
    number, heading = shot["chapter"]
    body = [f'<g class="chapter"><rect x="84" y="65" width="81" height="65" rx="14" fill="{C["badge"]}"/>',
            f'<text x="124" y="111" text-anchor="middle" fill="{C["number"]}" font-size="{SIZE["number"]}">{number:02}</text>',
            f'<text x="192" y="114" font-size="{SIZE["heading"]}" fill="{C["heading"]}">{escape(heading)}</text></g>',
            f'<path d="M114 876 H1806" stroke="{C["rule"]}" stroke-width="2"/>']
    notes = shot["notes"] if phrases else shot["notes"][-1:]
    for index, message, term in notes:
        time = 0 if not phrases or index == shot["at"] else round(phrases[index]["offset"] - .04, 3)
        if term:
            start, _, end = message.partition(term)
            text = escape(start) + f'<tspan fill="{C["highlight"]}">' + escape(term) + '</tspan>' + escape(end)
        else:
            text = escape(message)
        body.append(f'<g class="prop hold takeaway" style="--t:{max(0, time)}s">'
                    f'<rect y="882" width="1920" height="198" fill="{BG[shot["bg"]]}"/>'
                    f'<text x="960" y="993" text-anchor="middle" font-size="{SIZE["note"]}" fill="{C["note"]}">{text}</text></g>')
    return "".join(body)


def render_scene(q, sc, seg, idx):
    content = []
    for shot in sc["shots"]:
        t = cut(shot, seg["phrases"])
        mode = " guided" if "chapter" in shot else ""
        content.append(f'<div class="shot{mode}" style="--at:{t}s;background:{BG[shot["bg"]]}">')
        if "photo" in shot:
            src = shot["photo"].get("src", "")
            if src and not lesson_photo(src):
                raise ValueError("写真のファイル名を確認してください")
            if src:
                content.append(f'<img class="photo" alt="" src="{escape(src)}"/>')
        content.append('<svg class="art" width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">')
        content.extend(paint(layer, shot, seg["phrases"]) for layer in shot["layers"])
        content.append(guide(shot, seg["phrases"]))
        content.append('</svg></div>')
    sid = escape(sc["id"])
    return (f'<section class="slide" id="{sid}" data-composition-id="{sid}" data-no-timeline="true" '
            'data-start="{{START}}" data-duration="{{DUR}}" style="--scene-start:{{START}}s;--scene-dur:{{DUR}}s">'
            + "".join(content) + '</section>')


def layout_process(headline, steps):
    """一組ずつ、操作から結果へ視線を移す。"""
    shots = []
    for i, pair in enumerate(steps):
        at = 2*i
        a, b = pair["action"], pair["result"]
        shots.append(dict(at=at, bg="night", chapter=[i+1, headline],
                          notes=[[at, a["detail"], ""], [at+1, b["detail"], ""]],
                          layers=[[at, 0, "accent", 480, 390, 1, "操作", "hold"],
                                  [at, .05, "white", 480, 560, 1, a["label"], "rise"],
                                  [at, .48, "lightarrow", 960, 525, .8, "", "pop"],
                                  [at+1, 0, "accent", 1440, 390, 1, "結果", "hold"],
                                  [at+1, .05, "lime", 1440, 560, .9, b["label"], "rise"]]))
    return dict(shots=shots)


def proofs(q, sc):
    """写真とアニメーションを除き、各カットの最後の要点を残す。"""
    for shot in sc["shots"]:
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080">'
                 f'<rect width="100%" height="100%" fill="{BG[shot["bg"]]}"/>']
        for _, _, kind, x, y, scale, value, motion, *extra in shot["layers"]:
            if motion == "fly":
                continue  # The travelling object fades away before the cut.
            parts.append(group(OBJECTS[kind](value), x, y, scale, extra[0] if extra else 0))
        yield "".join(parts) + guide(shot) + "</svg>"
