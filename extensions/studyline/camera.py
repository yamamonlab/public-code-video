"""Camera positions use paper coordinates and the same spoken cues as the drawing."""
from .graphics import W, H, number, require

TOP = 95


def reframe(body, shot, end, slide):
    """Nest relative transforms so a held position never drifts between moves."""
    moves = shot["camera"]
    require(isinstance(moves,list) and 1 <= len(moves) <= 8, "カメラの指示は1〜8件です")
    previous, done = -1, 0
    tags = []
    left, top, scale = 0, 0, 1
    for row in moves:
        require(isinstance(row,list) and len(row)==6, "カメラの項目数を確認してください")
        index, part, duration, zoom, x, y = row
        require(type(index) is int and shot["at"]<=index<end and number(part,0,.98)
                and index+part>previous and number(duration,.16,2) and number(zoom,1,2.8)
                and number(x,0,W) and number(y,TOP,H), "カメラの位置、倍率、開始順を確認してください")
        previous = index + part
        tx, ty = (0,0) if zoom==1 else (round(W/2-zoom*x,4),round((H+TOP)/2-zoom*y,4))
        require(W*(1-zoom)-1<=tx<=1 and H*(1-zoom)-1<=ty<=TOP*(1-zoom)+1, "カメラの中心が紙面の外に寄りすぎます")
        if slide:
            ph = slide["phrases"]
            start = round(ph[index]["offset"]+ph[index]["duration"]*part,3)
            finish = ph[end]["offset"]-.14 if end<len(ph) else slide["slide_duration"]
            require(done<=start and start+duration<=finish+.001, "カメラの動きが次の指示かカットに重なります")
            done = round(start+duration,3)
            style = (f"--t:{start}s;--d:{duration}s;--zoom:{zoom/scale:.7g};"
                     f"--pan-x:{(tx-left)/scale:.6f}px;--pan-y:{(ty-top)/scale:.6f}px")
            tags.append(f'<g class="camera-move" style="{style}">')
        left, top, scale = tx, ty, zoom
    if slide:
        return "".join(tags) + body + "</g>"*len(tags)
    return f'<g transform="translate({left} {top}) scale({scale})">{body}</g>'
