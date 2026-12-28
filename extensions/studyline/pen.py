"""Two separate pen passes on the same paper. Coordinates never change on seek."""
from math import hypot, sin


def ink(d, offset=0, portion=1, extra=""):
    return (f'<path d="{d}" pathLength="1" class="ink-line" '
            f'style="--lead:{offset:.3f};--part:{portion:.3f}" {extra}/>')


def stroke(x,y,u,v, lead=0, portion=1, seed=0):
    """A loose wrist curve and a lighter return line, with independent endpoints."""
    length = hypot(u-x,v-y)
    nx,ny = (y-v)/length,(u-x)/length
    bend = min(4.7,length*.029)
    out = []
    for i in (0,1):
        phase = x*.73+y*.41+u*.27+v*.13+seed+7.8*i
        def point(t,k,amplitude):
            along = length*t + sin(phase+1.41*k)*min(2.7,length*.03)
            across = sin(phase*1.71+k*2.04)*bend*amplitude
            return f"{x+ny*along+nx*across:.2f} {y-nx*along+ny*across:.2f}"
        d = (f"M{point(0,0,.61)} C{point(.3,1,1.42)} {point(.72,2,1.3)} {point(1,3,.62)}")
        out.append(ink(d,lead+portion*i*.12,portion*.88,
                       'opacity=".74" stroke-width="1.32"' if i else ""))
    return "".join(out)


def arrow(x,y,u,v,head):
    body = stroke(x,y,u,v,portion=.82 if head else 1)
    if head:
        dx,dy = u-x,v-y
        k = 15/hypot(dx,dy)
        a,b = u-k*dx, v-k*dy
        body += ink(f"M{a+k*dy*.51:.2f} {b-k*dx*.51:.2f} Q{a:.2f} {b:.2f} {u} {v} "
                    f"L{a-k*dy*.49:.2f} {b+k*dx*.49:.2f}",.78,.22)
    return body


def frame(width,height,color,fill,weight,seed=0):
    x,y = width/2,height/2
    corners = [(-x,-y),(x,-y),(x,y),(-x,y),(-x,-y)]
    lines = "".join(stroke(*a,*b,i*.21,.37,seed) for i,(a,b) in enumerate(zip(corners,corners[1:])))
    base = f"M{-x+.3} {-y+1} L{x+1.4} {-y-.6} {x-.65} {y+1.2} {-x-1.3} {y-.3}Z"
    return (f'<g class="sketch" stroke="{color}" stroke-width="{weight}" stroke-linecap="round" fill="none">'
            f'<path class="wash" fill="{fill}" stroke="none" d="{base}"/>{lines}</g>')


def figure():
    """One blank head, a spine, two arms and two legs."""
    pieces = ["M2 -33 C-14 -32 -23 -43 -22 -57 C-21 -72 -10 -80 3 -79 "
              "C17 -79 25 -68 24 -54 C23 -41 15 -32 -2 -33",
              "M.8 -33 Q-.6 -2 1 29", "M0 -19 Q-17 -3 -34 9",
              "M0 -18 Q17 -4 35 6", "M1 27 Q-11 48 -26 76","M1 27 Q17 52 27 75"]
    return "".join(ink(d,start,span) for d,start,span in zip(
        pieces,[0,.29,.47,.57,.7,.8],[.33,.25,.16,.17,.2,.2]))
