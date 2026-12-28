"""Validate every cut and entrance against its own narration before render."""
from math import isfinite
from code_as_video.assets import NAME, lesson_photo

from .scenes import BG, EFFECTS, OBJECTS, cut, cue


def number(x, low, high):
    return type(x) in (float, int) and low <= x <= high and isfinite(x)


def valid(layer, start, end):
    if not isinstance(layer, list) or len(layer) not in (8, 9, 12):
        return False
    index, lag, obj, x, y, scale, value, effect, *extra = layer
    if not (type(index) is int and start <= index < end and number(lag, 0, .96)
            and obj in OBJECTS and number(x, 0, 1920) and number(y, 0, 1080)
            and number(scale, .1, 4) and isinstance(value, str) and len(value) <= 18
            and effect in EFFECTS and (not extra or number(extra[0], -180, 180))):
        return False
    if effect != "fly":
        return len(extra) < 2
    return (len(extra) == 4 and extra[0] == 0 and number(extra[1], -1920, 1920)
            and number(extra[2], -1080, 1080) and number(extra[3], .1, 4))


def validate(scene, slide=None):
    shots, count = scene["shots"], len(scene["phrases"])
    starts = [s["at"] for s in shots] + [count]
    if not shots or starts[0] != 0 or any(type(n) is not int for n in starts) or sorted(set(starts)) != starts:
        raise ValueError("カットの開始句を0から順に指定してください")
    for i, shot in enumerate(shots):
        if shot["bg"] not in BG or not 1 <= len(shot["layers"]) <= 40:
            raise ValueError("背景か部品数を確認してください")
        if "photo" in shot:
            photo = shot["photo"]
            if not isinstance(photo, dict) or not (
                    (set(photo) == {"asset"} and isinstance(photo["asset"], str) and NAME.fullmatch(photo["asset"]))
                    or ("asset" not in photo and lesson_photo(photo.get("src")))):
                raise ValueError("写真の名前かファイル名を確認してください")
        if "chapter" in shot or "notes" in shot:
            number_id, label = shot["chapter"]
            if (type(number_id) is not int or not 1 <= number_id <= 99 or not isinstance(label, str)
                    or not 1 <= len(label.strip()) <= 24 or not shot["notes"]):
                raise ValueError("章番号と短い見出しと要点が必要です")
            previous = starts[i] - 1
            for j, (index, text, term) in enumerate(shot["notes"]):
                if (type(index) is not int or not previous < index < starts[i+1]
                        or (j == 0 and index != starts[i]) or not isinstance(text, str)
                        or not 1 <= len(text.strip()) <= 26 or not isinstance(term, str) or term not in text):
                    raise ValueError("要点はカットの先頭から一行ずつ、強調語は本文から選びます")
                if slide and slide["phrases"][index]["offset"] >= slide["slide_duration"]:
                    raise ValueError("要点が発話の範囲外です")
                previous = index
        for layer in shot["layers"]:
            if not valid(layer, starts[i], starts[i+1]):
                raise ValueError(f"カット{i+1}の部品か、表示する句を確認してください")
            if slide:
                ph = slide["phrases"]
                until = cut(shots[i+1], ph) if i+1 < len(shots) else slide["slide_duration"]
                if not 0 <= cue(layer, shot, ph) < until <= slide["slide_duration"]:
                    raise ValueError(f"カット{i+1}の表示が発話の範囲外です")


def quality(q, seg=None):
    issues = []
    for i, scene in enumerate(q["scenes"]):
        try:
            validate(scene, seg["slides"][i] if seg else None)
        except (KeyError, TypeError, ValueError, IndexError) as err:
            issues.append(f"{scene['id']} の絵と実測時刻を確認してください　{err}")
    return issues


def shape(q):
    return quality(q)
