"""Run the exact geometry and timing rules before generating files."""
from .scenes import frames


def quality(doc, seg=None):
    issues = []
    for i,sc in enumerate(doc["scenes"]):
        try:
            slide = seg["slides"][i] if seg else None
            list(frames(sc.get("actors", doc.get("actors", {})), sc, slide))
        except (KeyError, TypeError, ValueError, IndexError) as err:
            issues.append(f"{sc['id']} の線画の指定を確認してください　{err}")
    return issues


def shape(doc):
    return quality(doc)
