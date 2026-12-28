"""Draw each object around its own origin. Input captions are always plain text."""
import json
from html import escape
from pathlib import Path

TOKENS = json.loads(Path(__file__).with_name("design.json").read_text(encoding="utf-8"))
C, SIZE = TOKENS["colors"], TOKENS["type"]
INK, PAPER, SUN, FIRE, SEA, LIME = (C[key] for key in ("ink", "paper", "sun", "fire", "sea", "lime"))


def box(x, y, w, h, color, radius=0, stroke=0, line=INK):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{color}" stroke="{line}" stroke-width="{stroke}"/>')


def dot(x, y, r, color, stroke=0, line=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="{line}" stroke-width="{stroke}"/>'


def path(d, fill="none", stroke=0, color=INK, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{stroke}" {extra}/>'


def label(x, y, text, size, color=INK, font="jp"):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{color}" class="{font}">{escape(text)}</text>'


def group(content, x=0, y=0, scale=1, angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">{content}</g>'


def shine(x, y, s=1, color=SUN):
    return group(path("M0 -39 Q4 -4 30 0 Q3 4 0 39 Q-4 4 -30 0 Q-4 -4 0 -39", color), x, y, s)


def cup(_):
    steam = "".join(f'<g class="steam s{i}">' + path(f"M{x} -123 q-35 -32 0 -61 t0 -67", "none", 12, PAPER) + "</g>"
                    for i, x in enumerate([-64, 0, 64]))
    return (steam + f'<ellipse cx="10" cy="152" rx="235" ry="48" fill="{C["shadow"]}" opacity=".18"/>'
            + f'<ellipse cx="0" cy="134" rx="231" ry="50" fill="{C["saucer"]}" stroke="{C["ink"]}" stroke-width="9"/>'
            + path("M130 -41 Q286 -101 209 39 Q180 74 128 62", "none", 43)
            + path("M130 -41 Q286 -101 209 39 Q180 74 128 62", "none", 25, PAPER)
            + path("M-171 -76 Q-158 123 -67 142 Q0 158 70 142 Q162 112 171 -76Z", PAPER, 9)
            + path("M-163 -41 Q-141 151 -29 137 Q-94 105 -97 -19Z", C["foam"])
            + f'<ellipse cy="-76" rx="171" ry="57" fill="{C["paper"]}" stroke="{C["ink"]}" stroke-width="9"/>'
            + f'<ellipse cy="-73" rx="149" ry="41" fill="{C["coffee"]}"/>'
            + path("M-4 -47 C-230 -101 -25 -110 0 -83 C29 -111 186 -88 -4 -47", PAPER)
            + path("M0 -54 Q-51 -79 -34 -83 Q-24 -84 0 -65 Q54 -96 54 -78Z", C["foamshadow"])
            + shine(-204, -126, .7) + shine(191, -180, 1.3))


def ticket(number):
    outline = "M-192 -241 " + " ".join("l16 14 16 -14" for _ in range(12))
    outline += " V103 a23 23 0 0 0 0 46 V231 " + " ".join("l-16 14 -16 -14" for _ in range(12))
    outline += " V149 a23 23 0 0 0 0 -46Z"
    barcode = "".join(box(i * 8 - 132, 169, w, 39, INK) for i, w in enumerate(
        [6, 2, 3, 2, 6, 5, 1, 6, 1, 3, 2, 6, 7, 2, 4, 6, 3, 2, 2, 6, 2, 3, 5, 7, 1, 5, 1, 1, 4, 2, 4, 4, 2, 6]))
    return (group(path(outline, INK, 7), 14, 17) + path(outline, PAPER, 7)
            + label(0, -154, "引換券", SIZE["coupon"]) + path("M-143 -124 H143", "none", 4)
            + label(0, 69, number, SIZE["serial"], INK, "num")
            + path("M-154 126 H154", "none", 4, INK, 'stroke-dasharray="8 14"') + barcode)


def screen(title):
    return (box(-223, -140, 464, 329, INK, 34) + box(-236, -155, 464, 322, C["paperedge"], 34, 9)
            + box(-214, -135, 420, 246, C["screen"], 18, 6)
            + path("M-207 -121 H-66 L-186 104 H-207Z", C["rim"])
            + box(-183, 131, 79, 9, INK, 5) + dot(172, 137, 9, C["gray"])
            + label(0, 254, title, SIZE["display"]))


def digits(value):
    return (box(-211, -132, 414, 240, C["stem"], 14)
            + path("M-202 -121 H-98 L-195 96 H-202Z", C["leaf"])
            + label(-4, 58, value, SIZE["digits"], LIME, "num") + dot(172, 137, 12, SEA, 4)
            + path("M250 -126 l47 -35 M268 -68 l57 -8 M263 -9 l46 23", "none", 14, FIRE))


def dark(_):
    return (box(-212, -132, 416, 240, C["edge"], 15)
            + path("M-4 -69 V-12 M-40 -48 A54 54 0 1 0 32 -48", "none", 14, C["caramel"])
            + dot(172, 137, 11, FIRE, 4))


def waiting(value):
    return (box(-212, -132, 416, 240, C["foliage"], 15)
            + label(-4, 31, value or "– –", SIZE["idle"], C["glass"], "num") + dot(172, 137, 12, SEA, 4))


def button(state):
    return (box(-155, -52, 311, 173, INK, 45) + box(-162, -77, 310, 173, C["foam"], 44, 9)
            + box(-162, -92, 310, 141, PAPER, 44, 9) + dot(104, 14, 8, INK) + dot(-118, 14, 8, INK)
            + ('<g class="press">' if state == "press" else "<g>") + box(-100, -121, 190, 136, C["brick"], 56, 8)
            + box(-100, -130, 190, 110, FIRE, 50, 8)
            + path("M-69 -82 q5 -24 30 -24 h35", "none", 9, C["butter"]) + "</g>")


def hand(_):
    return ('<g class="tap">'
            + path("M-45 -682 L130 -682 L114 -263 H-39Z", C["darkleaf"], 8)
            + path("M86 -613 L83 -307", "none", 6, SEA)
            + path("M-35 -291 H103 L119 -235 Q154 -194 147 -144 Q146 -117 119 -119 "
                   "Q109 -92 82 -106 Q65 -82 31 -99 V-34 Q30 0 0 0 Q-30 0 -30 -34 V-125 "
                   "Q-52 -94 -79 -113 Q-101 -127 -84 -165 L-46 -239Z", C["amber"], 8)
            + path("M-30 -125 V-166 Q-29 -194 -4 -194 Q31 -194 31 -164 V-99 M82 -106 V-157 "
                   "M119 -119 V-153", "none", 7)
            + box(-66, -325, 206, 63, SEA, 16, 8) + dot(106, -295, 10, PAPER, 5) + "</g>")


def radio(_):
    ticks = "".join(path(f"M{x} -102 v{28 if i % 5 == 0 else 14}", "none", 4, PAPER)
                    for i, x in enumerate(range(42, 248, 10)))
    grille = "".join(dot(x, y, 6, INK) for x in range(-253, -16, 22) for y in range(-89, 124, 22)
                     if (x + 133)**2 + (y - 17)**2 < 113**2)
    return (path("M-203 -145 v-60 q0 -29 27 -29 h270 q34 0 34 33 v60", "none", 21, C["bluegray"])
            + path("M201 -162 L304 -321", "none", 10, C["bluegray"]) + dot(304, -321, 13, FIRE, 6)
            + box(-248, 147, 86, 56, INK, 14) + box(168, 147, 86, 56, INK, 14)
            + box(-288, -148, 612, 341, INK, 48) + box(-304, -166, 612, 341, FIRE, 46, 10)
            + box(-275, -135, 298, 280, C["coral"], 38, 6) + grille
            + box(36, -130, 232, 117, INK, 13) + ticks + box(53, -52, 199, 5, SEA)
            + '<g class="tune">' + box(72, -118, 8, 91, SUN) + "</g>"
            + dot(105, 74, 55, INK) + dot(100, 68, 52, PAPER, 8)
            + '<g class="turn">' + path("M100 68 L76 46", "none", 11) + '</g>'
            + dot(219, 75, 44, INK) + dot(215, 69, 41, PAPER, 8)
            + path("M215 69 L224 45", "none", 9))


def beacon(_):
    return (path("M-94 160 L0 -142 L94 160 M-67 78 L44 4 M67 78 L-44 4 M-79 124 H79", "none", 14, C["metal"])
            + dot(0, -144, 31, FIRE, 8)
            + "".join(f'<g class="beams s{i}">' +
                      path(f"M{-r} {-144-r} q{-r} {r} 0 {2*r} M{r} {-144-r} q{r} {r} 0 {2*r}",
                           "none", 14, FIRE) + "</g>" for i, r in enumerate([60, 106, 152])))


def plant(_):
    leaves = "".join(group(path("M0 0 Q-98 -81 -1 -175 Q64 -113 0 0", col, 6)
                           + path("M0 15 V-112", "none", 4), 0, 0, 1, angle)
                     for angle, col in [(-61, C["moss"]), (60, C["green"]), (-27, SEA), (18, C["lightgreen"])])
    return leaves + path("M-82 -10 H82 L57 112 H-59Z", FIRE, 7) + box(-90, -21, 180, 31, SUN, 10, 6)


def lamp(_):
    return (path("M0 -340 V-61", "none", 7) + dot(0, 29, 43, C["cream"], 6)
            + path("M-126 16 Q-113 -66 0 -66 Q113 -66 126 16Z", SUN, 7)
            + box(-26, -86, 52, 24, INK, 7))


def counter(_):
    tiles = "".join(path(f"M{i} -92 V190", "none", 4, C["rust"]) for i in range(-940, 990, 60))
    return (box(-970, -144, 1940, 340, C["clay"]) + tiles
            + box(-968, -199, 1936, 78, C["pastel"], 0, 7) + box(-970, -159, 1940, 33, C["wood"], 0, 6))


def wall(_):
    tiles = "".join(path(f"M-960 {y} H960", "none", 3, C["peach"]) for y in range(-480, 540, 90))
    tiles += "".join(path(f"M{x} -540 V540", "none", 3, C["peach"]) for x in range(-920, 960, 90))
    return (box(-960, -540, 1920, 1080, C["chalk"]) + tiles + group(lamp(""), -839, -409, .82)
            + group(lamp(""), 833, -409, .82) + box(-960, 359, 1920, 181, C["sage"])
            + box(-960, 345, 1920, 30, C["olive"], 0, 6)
            + group(plant(""), -837, 414, .87) + group(plant(""), 825, 411, 1.1))


def hub(title):
    return (box(-108, -108, 235, 235, INK, 58) + box(-118, -118, 235, 235, SUN, 57, 10)
            + dot(-50, 0, 20, PAPER, 7) + path("M-30 0 H-8 Q4 0 4 -15 V-42 Q4 -57 20 -57 H44 "
              "M-20 0 H-8 Q4 0 4 15 V42 Q4 57 20 57 H44", "none", 13)
            + dot(57, -57, 20, PAPER, 7) + dot(57, 57, 20, PAPER, 7)
            + label(0, 200, title, SIZE["caption"]))


def books(_):
    def volume(width, color):
        return (box(-width/2, -39, width, 78, color, 12, 7)
                + box(-width/2+23, -22, width-24, 45, PAPER, 8, 5)
                + path(f"M{-width/2+54} -6 h{width-74} M{-width/2+42} 7 h{width-62}", "none", 3, C["brown"]))
    return (group(volume(360, SEA), 0, 91) + group(volume(310, FIRE), -17, 14, 1, -2)
            + group(volume(333, SUN), 12, -68) + path("M65 -69 v89 l28 -23 30 25 V-69Z", FIRE, 6)
            + shine(198, -106) + shine(-216, 4, .76, SEA))


def phone(value):
    return (box(-146, -237, 304, 499, INK, 55) + box(-153, -249, 304, 499, C["fern"], 52, 8)
            + box(-135, -230, 267, 464, PAPER, 42, 7) + box(-64, -232, 120, 30, INK, 14)
            + box(-53, 200, 100, 9, INK, 5) + label(0, 54, value, SIZE["phone"], INK, "num"))


def mail(_):
    return (box(-107, -67, 223, 154, INK, 22) + box(-112, -76, 223, 154, SUN, 22, 8)
            + path("M-100 -60 L-7 13 Q0 19 8 13 L98 -60 M-100 63 L-32 -7 M100 63 L33 -7", "none", 8)
            + dot(90, -66, 30, FIRE, 7) + label(90, -55, "1", SIZE["badge"], PAPER, "num"))


def clock(_):
    ticks = "".join(group(path("M0 -129 V-109", "none", 6), angle=30 * i) for i in range(12))
    return (dot(12, 13, 163, INK) + dot(0, 0, 163, PAPER, 11) + ticks
            + path("M0 0 L-52 -48", "none", 15) + '<g class="tick">' + path("M0 0 V-93", "none", 10, FIRE)
            + '</g>' + dot(0, 0, 13, INK))


def arrow(color):
    return path("M-149 0 H131 M92 -39 L137 0 L92 39", "none", 13, color)


def line(_):
    return path("M-149 0 H132 M112 -14 L132 0 L112 14", "none", 4, C["steel"])


def caption(value):
    return label(0, 17, value, SIZE["name"], C["ivory"])


def packet(value):
    return dot(4, 6, 58, INK) + dot(0, 0, 58, FIRE, 7) + label(0, 20, value, SIZE["ball"], PAPER, "num")


def off(_):
    return (dot(0, 0, 68, FIRE, 8) + path("M-26 -26 L26 26 M26 -26 L-26 26", "none", 14, PAPER))


def printer(_):
    return (box(-195, -198, 393, 203, INK, 17) + box(-151, -264, 302, 185, PAPER, 13, 8)
            + box(-297, -127, 619, 318, INK, 38) + box(-308, -146, 612, 317, SEA, 38, 10)
            + box(-308, -146, 612, 156, PAPER, 38, 9) + box(-236, -93, 201, 48, INK, 9)
            + dot(172, -71, 20, FIRE, 7) + dot(237, -71, 20, LIME, 7)
            + box(-208, 59, 423, 78, INK, 16)
            + path("M-120 96 H120 L190 239 H-190Z", PAPER, 8)
            + path("M-76 140 H73 M-100 177 H105", "none", 8))


def paper(text, color):
    return (box(-103, -145, 234, 312, INK, 8)
            + path("M-119 -163 H56 L119 -99 V153 H-119Z", color, 8)
            + path("M56 -163 V-99 H119", PAPER, 8) + label(0, 17, text, SIZE["page"], INK)
            + path("M-70 61 H69 M-70 99 H11", "none", 10))


def ball(_):
    pentagon = path("M0 -65 L62 -20 L38 52 H-38 L-62 -20Z", INK)
    panels = "".join(group(path("M0 -63 V-116 L-58 -158 Q0 -182 58 -158 L0 -116", INK, 6)
                          + path("M58 -158 L81 -111 L121 -83", "none", 5), angle=72*i)
                     for i in range(5))
    return dot(0, 0, 172, PAPER, 9) + panels + pentagon


def server(_):
    return "".join(group(box(-195, -49, 412, 114, INK, 17)
                         + box(-206, -61, 416, 113, C["silver"], 19, 9)
                         + dot(-151, -3, 21, SEA, 6) + dot(-88, -3, 21, SUN, 6)
                         + "".join(box(x, -32, 12, 54, INK, 5) for x in range(43, 178, 24)),
                         0, y) for y in (-119, 0, 119))


# Each name is a reusable illustration, never input markup.
OBJECTS = dict(printer=printer, blue=lambda s: paper(s, C["blue"]), red=lambda s: paper(s, C["linen"]),
               line=line, name=caption, accent=lambda s: label(0, 17, s, SIZE["name"], C["mint"]),
               restore=lambda _: box(-116, -66, 232, 132, C["night"]) + line(""),
               ball=ball, server=server, cup=cup, ticket=ticket, screen=screen, digits=digits, dark=dark, wait=waiting,
               button=button, hand=hand, radio=radio, beacon=beacon, plant=plant, lamp=lamp,
               counter=counter, wall=wall, hub=hub, books=books, phone=phone, mail=mail, clock=clock,
               arrow=lambda _: arrow(INK), lightarrow=lambda _: arrow(PAPER), packet=packet, off=off,
               star=lambda _: shine(0, 0, 1, SUN), title=lambda s: label(0, 0, s, SIZE["title"]),
               white=lambda s: label(0, 0, s, SIZE["title"], PAPER), small=lambda s: label(0, 0, s, SIZE["small"]),
               pale=lambda s: label(0, 0, s, SIZE["small"], PAPER), lime=lambda s: label(0, 0, s, SIZE["emphasis"], LIME),
               term=lambda s: label(0, 0, s, SIZE["term"], INK, "num"),
               chip=lambda s: box(-151, -56, 302, 112, LIME, 56, 7) + label(0, 20, s, SIZE["chip"]),
               cross=off)
