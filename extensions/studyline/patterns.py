"""Shot recipes. Cues are indices into the approved phrases, never guessed seconds."""
from .graphics import TOKENS, length, require


def symbol(item):
    for field in ("label","detail"):
        words = item[field]
        for key in ("phone", "screen", "server"):
            if any(words.endswith(term) for term in TOKENS["objects"][key]):
                return key
        for key,terms in TOKENS["objects"].items():
            if any(term in words for term in terms):
                return key
    return None


def choose(steps):
    """Reversing the endpoints is evidence of a reply. A delay requires an explicit cue."""
    a, b = steps[:2]
    outgoing = [a["action"]["label"], a["result"]["label"]]
    incoming = [b["action"]["label"], b["result"]["label"]]
    reciprocal = len(steps)==2 and outgoing[0]!=outgoing[1] and outgoing==incoming[::-1]
    # Only exact role labels can assert a change of order. Topic words never decide it.
    passed = len(steps)==2 and outgoing[1] in ("遅延","通信待ち","一時停止") and incoming[1]=="先着"
    grouped = stale = valid_groups = False
    if len(steps) == 3:
        c = steps[2]
        valid_groups = (outgoing[0] != outgoing[1] and
                        b["action"]["label"] in TOKENS["grouping"]["together"] and
                        c["action"]["label"] in TOKENS["grouping"]["apart"])
        grouped = valid_groups and a["action"]["detail"] == "先に受付" and a["result"]["detail"] == "次に受付"
        stale = (outgoing[0] != outgoing[1] and outgoing == [c["action"]["label"],c["result"]["label"]] and
                 a["action"]["detail"] != c["action"]["detail"] and
                 a["result"]["detail"] == c["result"]["detail"])
    automatic = {"duplex":reciprocal, "overtake":passed, "grouping":grouped,
                 "polling":stale and incoming == ["照会","応答"], "compare":True}
    return next(key for key, ok in automatic.items() if ok)


def duplex(scene,actors):
    """The wire and the two named endpoints stay fixed while the messages reverse."""
    sid,steps=scene["id"],scene["steps"]
    base=sid+"displays"
    actors[base]=[]
    for x,role in ((222,"action"),(983,"result")):
        actors[base].extend([["display",x,334,1.17,"ink"],
                             ["ui",x,275,steps[0][role]["label"],"navy",26]])
    actors[sid+"link"]=[["wire",371,348,834,348,"blue"],["contact",375,348,1.31,"ink"],
                        ["contact",830,348,1.31,"ink"]]
    rows=[[0,0,base],[0,.01,sid+"link","draw",.56]]
    for i,(start,end,x,color,y) in enumerate(((438,769,983,"blue",202),(769,438,222,"lilac",498))):
        step=steps[i]
        pre=sid+str(i)
        actors[pre+"arrow"]=[["arrow",start,y,end,y,color]]
        actors[pre+"name"]=[["text",603,y-39 if not i else y+44,step["action"]["detail"],color,27]]
        actors[pre+"packet"]=[["mail",start,348,.77,color]]
        detail = step["result"]["detail"]
        actors[pre+"result"]=[["ui",x,353,detail,"navy",min(34,int(253/length(detail)))]]
        actors[pre+"line"]=[["wire",x-85,392,x+85,392,color]]
        rows += [[2*i,.04,pre+"name","write",.54],[2*i,.26,pre+"arrow","draw",.51],
                 [2*i,.42,pre+"packet","send",1.05,end-start,0],
                 [2*i+1,.08,pre+"result","fade",.34],[2*i+1,.49,pre+"line","draw",.45]]
    return rows


def overtake(scene,actors):
    """First request pauses. Second request passes it. Finish the first trip on its own row."""
    sid=scene["id"]
    actors[sid+"person"]=[["person",80,344,.82,"ink"]]
    rows=[[0,0,sid+"person"]]
    colors = ("blue", "red")
    for i,(step,y,color) in enumerate(zip(scene["steps"],(246,453),colors)):
        pre=sid+str(i)
        item=step["action"]
        actors[pre+"start"]=[["tag",261,y,item["label"],color,27],
                             ["text",261,y+67,item["detail"],"ink",23]]
        actors[pre+"path"]=[["arrow",396,y,822,y,color]]
        actors[pre+"token"]=[["tag",440,y,item["label"],color,21]]
        rows += [[2*i,.01,pre+"start","write",.55],[2*i,.22,pre+"path","draw",.55],
                 [2*i,.41,pre+"token","send" if i else "move",.84 if not i else 1.18,152 if not i else 337,0]]
    delay,arrival=[p["result"] for p in scene["steps"]]
    actors[sid+"clock"]=[["timer",592,164,.66,"gold"]]
    actors[sid+"hand"]=[["arm",592,164,.66,"gold"]]
    actors[sid+"why"]=[["text",726,159,delay["label"],"gold",24],
                       ["text",757,196,delay["detail"],"ink",21]]
    actors[sid+"second"]=[["tag",988,453,arrival["label"],colors[1],27],
                          ["text",988,523,arrival["detail"],"ink",25]]
    actors[sid+"tick"]=[["tick",1115,452,.85,"mint"]]
    rows.extend([[1,.02,sid+"clock","fade",.16],[1,.07,sid+"hand","sweep"],
                 [1,.23,sid+"why","write",.68],[3,.01,sid+"second","fade",.35],
                 [3,.24,sid+"tick","draw",.4]])
    return rows


def grouping(scene, actors):
    """Keep the accepted pair at the top. Draw the same items in one queue, then two lanes."""
    s = scene["id"]
    order, same, split = scene["steps"]
    first, second = order["action"], order["result"]
    front, back = "blue", "red"
    actors[s+"top"] = [["text",257,157,"受付順","ink",27],["tag",492,155,first["label"],front,25],
                       ["text",492,205,first["detail"],"navy",20]]
    actors[s+"next"] = [["arrow",611,155,707,155],["tag",839,155,second["label"],back,25],
                        ["text",839,205,second["detail"],"navy",20]]
    rows = [[0,.02,s+"top","write",.54],[1,.02,s+"next","write",.69]]
    for cue, pair, y, accent in ((2,same,318,"mint"),(4,split,517,"gold")):
        a, b = pair["action"], pair["result"]
        name = s+str(cue)
        actors[name+"case"] = [["text",161,y-9,a["label"],"ink",29],["text",161,y+37,a["detail"],"muted",21]]
        accent = {first["label"]:front, second["label"]:back}.get(b["label"],accent)
        actors[name+"result"] = [["tag",977,y-4,b["label"],accent,28],
                                 ["text",977,y+53,b["detail"],"ink",24]]
        rows += [[cue,.01,name+"case","write",.49],[cue+1,.04,name+"result","fade",.39]]
    actors[s+"lane"] = [["wire",309,266,711,266],["wire",309,375,711,375],
                        ["text",602,400,"先頭","muted",20]]
    actors[s+"lead"] = [["tag",605,321,first["label"],front,24]]
    actors[s+"behind"] = [["tag",404,321,second["label"],back,24]]
    actors[s+"out"] = [["arrow",737,321,842,321]]
    actors[s+"yes"] = [["tick",1113,314,.8,"mint"]]
    actors[s+"aside"] = [["tag",409,468,first["label"],front,24],["tag",409,566,second["label"],back,24]]
    actors[s+"paths"] = [["branch",535,468,821,508,front],["branch",535,566,821,526,back]]
    actors[s+"rule"] = [["wire",844,604,1110,604,"gold"]]
    return rows + [[2,.08,s+"lane","draw",.56],[2,.28,s+"lead","fade",.31],
                   [2,.56,s+"behind","fade",.31],[2,.73,s+"out","draw",.4],
                   [3,.48,s+"yes","draw",.39],[4,.12,s+"aside","write",.55],
                   [4,.43,s+"paths","draw",.74],[5,.48,s+"rule","draw",.61]]


def polling(scene, actors):
    """Animate a round trip before changing only the source. No implicit push to the viewer."""
    s = scene["id"]
    initial, query, change = scene["steps"]
    remote, local = initial["action"], initial["result"]
    actors[s+"host"] = [["display",249,340,1.13,"ink"],["ui",249,283,remote["label"],"navy",25]]
    for name, value in (("old",remote["detail"]),("new",change["action"]["detail"])):
        actors[s+name] = [["ui",249,360,value,"blue",min(47,int(237/length(value)))]]
    # Keep the button and the local readout visible through the last sentence.
    actors[s+"client"] = [["phone",934,334,1.47,"ink"],["ui",934,230,local["label"],"navy",21],
                          ["key",934,427,.68,"navy"],["ui",934,427,"更新","mat",20],
                          ["person",1117,349,.89,"ink"]]
    value = local["detail"]
    pieces = [value] if length(value)<=6 else [value[:5],value[5:]]
    actors[s+"visible"] = [["ui",934,327+(i-(len(pieces)-1)/2)*30,part,"navy",min(37,int(134/length(part)))]
                           for i,part in enumerate(pieces)]
    rows = [[0,0,s+"host","write",.57],[0,.34,s+"old","fade",.32],
            [1,.01,s+"client","write",.61],[1,.36,s+"visible","fade",.41]]
    for cue, part, start, end, color, y, ty in (
            (2,"action",811,425,"lilac",259,210),(3,"result",425,811,"blue",411,467)):
        name = s+str(cue)
        msg = query[part]
        actors[name+"caption"] = [["text",618,ty,msg["label"]+"　"+msg["detail"],color,23]]
        actors[name+"route"] = [["arrow",start,y,end,y,color]]
        actors[name+"signal"] = [["dot",start,y,1.5,color]]
        rows += [[cue,.03,name+"caption","write",.61],[cue,.21,name+"route","draw",.57],
                 [cue,.41,name+"signal","send",1.04,end-start,0]]
    actors[s+"clock"] = [["timer",618,336,.75,"gold"]]
    actors[s+"hand"] = [["arm",618,336,.74,"gold"]]
    actors[s+"callout"] = [["ring",249,360,min(1.65,max(1.02,.36*length(change["action"]["detail"]))),"blue"]]
    actors[s+"circle"] = [["ring",934,327,1.05,"red"]]
    actors[s+"note"] = [["text",603,572,"次に聞くまで、手元はそのまま","ink",30]]
    actors[s+"rule"] = [["wire",390,608,573,608,"red"]]
    return rows + [[4,.01,s+"old","hide"],[4,.18,s+"new","fade",.35],
                   [4,.42,s+"callout","draw",.51],[4,.1,s+"clock","fade",.24],
                   [4,.22,s+"hand","sweep"],[5,.03,s+"circle","draw",.51],
                   [5,.25,s+"note","write",.68],[5,.63,s+"rule","draw",.45]]


def card(x, y, item, color, size=26):
    return [["tag",x,y,item["label"],color,size], ["text",x,y+59,item["detail"],"white",size-3]]


def compare(scene, actors, start, count):
    """One row per cause/result pair. Reveal the right cell only when it is spoken."""
    steps = scene["steps"]
    sid = scene["id"]
    actors[sid+"table"] = [["text",305,134,"操作","blue",23],["text",900,134,"結果","gold",23],
                           ["wire",97,168,1108,168]]
    rows = [[2*start,0,sid+"table"]]
    for i in range(start,start+count):
        step = steps[i]
        y = 199 + (i-start+.27)*420/count
        name = sid+"r"+str(i)
        color = ("blue","lilac","orange")[i-start]
        size = 28 if count==2 else 25
        actors[name+"a"] = card(305,y,step["action"],color,size)
        actors[name+"b"] = card(900,y,step["result"],color,size)
        icon = symbol(step["action"])
        if icon:
            actors[name+"icon"] = [[icon,117,y+23,.52,"ink"]]
            rows.append([i*2,.02,name+"icon","press" if icon=="switch" else "fade",.44])
        actors[name+"path"] = [["arrow",476,y,729,y]]
        actors[name+"dot"] = [["dot",484,y,1.27,color]]
        actors[name+"rule"] = [["wire",826,y+89,974,y+89,color]]
        rows.extend([[i*2,.04,name+"a","write"],[i*2,.28,name+"path","draw",.62],
                     [i*2,.45,name+"dot","send",.96,237,0],
                     [i*2+1,.04,name+"b","fade"],[i*2+1,.46,name+"rule","draw",.48]])
        if any(q in step["action"]["text"] for q in ("？","?")):
            actors[name+"clock"] = [["timer",603,y+57,.56,"blue"]]
            actors[name+"hand"] = [["arm",603,y+57,.5,"blue"]]
            rows.extend([[i*2,.1,name+"clock","fade",.23],[i*2,.2,name+"hand","sweep"],
                         [i*2+1,0,name+"clock","hide"],[i*2+1,0,name+"hand","hide"]])
    return rows
