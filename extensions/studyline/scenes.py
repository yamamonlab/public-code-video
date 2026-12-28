"""Draw each cut on the same canvas, on the clock supplied by Code as Video."""
from dataclasses import dataclass
from pathlib import Path
import re
from .graphics import C, TOKENS, W, H, heading, number, picture, primitive, require
from .camera import TOP, reframe

CSS = Path(__file__).with_name("studyline.css")
EXAMPLES = {"printer": "print-queue"}
TIMES = TOKENS["duration"]
NAME = re.compile(r"[a-z][a-z0-9_-]{0,39}")


@dataclass
class Layer:
    name: str
    effect: str
    body: str
    start: float
    duration: float
    dx: float = 0
    dy: float = 0
    stop: float | None = None

    def svg(self, proof):
        if proof:
            if self.stop is not None or self.effect in ("send","wave"):
                return ""
            return f'<g transform="translate({self.dx} {self.dy})">{self.body}</g>'
        style = (f"--t:{self.start}s;--d:{self.duration}s;--dx:{self.dx}px;--dy:{self.dy}px")
        out = f'<g class="element {self.effect}" style="{style}">{self.body}</g>'
        if self.effect == "fixed":
            out = self.body
        if self.stop is not None:
            # A temporary moving parcel appears at its cue. Permanent objects can start on stage.
            if self.effect == "move":
                out = f'<g class="element still" style="--t:{self.start}s">{out}</g>'
            out = f'<g class="hide" style="--t:{self.stop}s;--d:{TIMES["hide"]}s">{out}</g>'
        return out


def cut(index, phrases):
    return max(0, round(phrases[index]["offset"]-.14,3)) if index else 0


def layers(actors, shot, end, slide=None):
    first = shot["at"]
    require(1 <= len(shot["layers"]) <= 48, "各カットに1〜48個の表示指示が必要です")
    active, ordered = {}, []
    for row in shot["layers"]:
        i, delay, name, *motion = row
        require(type(i) is int and first<=i<end and number(delay,0,.98) and NAME.fullmatch(name),
                "表示する句と部品名を確認してください")
        action, *args = motion or ["still"]
        dx,dy = 0,0
        if action in ("move","send"):
            span,dx,dy = args
            require(number(dx,-W,W) and number(dy,-H,H), "移動距離を確認してください")
        else:
            span, = args or [TIMES[action]]
            require(action in TIMES and (not args or action not in ("hide","still")), "動作名か長さが無効です")
        require(number(span,0 if action=="still" else .08,6), "動きの秒数を確認してください")
        start = i + delay
        if slide is not None:
            ph = slide["phrases"]
            start = round(ph[i]["offset"]+delay*ph[i]["duration"],3)
            if i==first and delay==0 and action=="still":
                start = cut(first,ph)
            finish = cut(end,ph) if end<len(ph) else slide["slide_duration"]
            require(0 <= start < finish <= slide["slide_duration"], f"{name} の開始が発話の範囲外です")
            if action=="sweep" and not args and i+1<end:
                span = min(6,ph[i+1]["offset"]-start)
            if action in ("move","send","draw","write","light","wave","sweep"):
                require(finish-start>=.25, f"{name} を早く開始してください")
            span = round(min(span,finish-start),3)
        if action=="hide":
            require(name in active and active[name].start < start, f"{name} は表示されていません")
            active.pop(name).stop = start
            continue
        require(name not in active and 1<=len(actors[name])<=16, f"{name} が重複、または内容が不正です")
        body = "".join(primitive(v,dx,dy) for v in actors[name])
        actor = Layer(name,action,body,start,span,dx,dy)
        if action=="still" and i==first and not delay:
            actor.effect = "fixed"
        ordered.append(actor)
        if action not in ("send","wave"):
            active[name] = actor
    return ordered


def make_room(actors, shot, shapes, end, slide):
    """Start a group nearer the centre. Validate the starting and resting poses."""
    if "shift" not in shot:
        return "".join(o.svg(slide is None) for o in shapes)
    cue, fraction, duration, dx, dy, names = shot["shift"]
    require(type(cue) is int and shot["at"]<=cue<end and number(fraction,0,.98)
            and number(duration,.16,2) and number(dx,-W,W) and number(dy,-H,H)
            and isinstance(names,list) and names and len(set(names))==len(names),
            "移動の時刻と対象を確認してください")
    for name in names:
        matches = [o for o in shapes if o.name==name]
        require(len(matches)==1 and matches[0].effect not in ("send","move","wave"),
                "一度だけ登場する部品を指定してください")
        for item in actors[name]:
            primitive(item,dx,dy)
    if slide is None:
        return "".join(o.svg(True) for o in shapes)
    ph = slide["phrases"]
    at = round(ph[cue]["offset"]+fraction*ph[cue]["duration"],3)
    limit = cut(end,ph) if end<len(ph) else slide["slide_duration"]
    require(at+duration<=limit+.001, "移動が次のカットに重なります")
    style = f"--shift-at:{at}s;--shift-time:{duration}s;--from-x:{dx}px;--from-y:{dy}px"
    return "".join(f'<g class="make-room" style="{style}">{o.svg(False)}</g>'
                   if o.name in names else o.svg(False) for o in shapes)


def frames(actors, sc, slide=None):
    shots, total = sc["shots"], len(sc["phrases"])
    starts = [shot["at"] for shot in shots] + [total]
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", sc["id"]) and shots and starts[0]==0 and all(type(x) is int for x in starts)
            and starts==sorted(set(starts)), "カットの開始句と場面名を確認してください")
    for j,shot in enumerate(shots):
        fields = {"at","chapter","layers"}
        if "shift" in shot:
            fields.add("shift")
        if "camera" in shot:
            fields.add("camera")
        if "photo" in shot:
            fields.update(("photo","box"))
        require(set(shot)==fields, "線画の項目を確認してください")
        start = cut(starts[j],slide["phrases"]) if slide else 0
        changed = shots[j-1]["chapter"] != shot["chapter"] if j else sc["id"] != "answer"
        title = heading(shot["chapter"], start if changed and slide else None)
        shapes = layers(actors,shot,starts[j+1],slide)
        body = make_room(actors,shot,shapes,starts[j+1],slide)
        require(body, "表示する部品を残してください")
        if "photo" in shot:
            body = picture(shot["photo"],shot["box"]) + body
        if "camera" in shot:
            body = reframe(body,shot,starts[j+1],slide)
            body += f'<rect width="{W}" height="{TOP}" fill="{TOKENS["canvas"]["paper"]}"/>' + title
            title = ""
        yield start, (f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 {W} {H}">'
                      f'<rect width="{W}" height="{H}" fill="{TOKENS["canvas"]["paper"]}"/>{title}{body}</svg>')


def render_scene(q,sc,seg,idx):
    content = "".join(f'<div class="drawing" style="--at:{t}s">{svg}</div>'
                      for t,svg in frames(sc.get("actors", q.get("actors", {})),sc,seg))
    sid = sc["id"]
    return (f'<section class="slide" id="{sid}" data-composition-id="{sid}" data-no-timeline="true" '
            'data-start="{{START}}" data-duration="{{DUR}}" style="--scene-start:{{START}}s;--scene-dur:{{DUR}}s">'
            + content + '</section>')


def layout_process(headline, steps):
    """共通台本の操作と結果を、読み上げる順に描く。"""
    from . import patterns
    actors, shots = {}, []
    scene = dict(id="step", steps=steps)
    kind = patterns.choose(steps)
    if kind == "compare":
        count = 2 if len(steps) == 4 else len(steps)
        for start in range(0, len(steps), count):
            rows = patterns.compare(scene, actors, start, count)
            shots.append(dict(at=2*start, chapter=[len(shots)+1, headline], layers=rows))
    else:
        recipe = {"duplex": patterns.duplex, "grouping": patterns.grouping,
                  "polling": patterns.polling, "overtake": patterns.overtake}[kind]
        shots.append(dict(at=0, chapter=[1, headline], layers=recipe(scene, actors)))
    return dict(pattern=kind, actors=actors, shots=shots)


def proofs(q, sc):
    actors = sc.get("actors", q.get("actors", {}))
    scene = dict(sc, shots=[{k: v for k, v in shot.items() if k not in ("photo", "box")}
                            for shot in sc["shots"]])
    for _, svg in frames(actors, scene):
        yield svg
