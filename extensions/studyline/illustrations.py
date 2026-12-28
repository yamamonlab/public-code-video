"""Original board symbols and working surfaces for the order display."""
from .pen import figure, frame


def illustrations(colors, fill, path, rect):
    ink, paper = colors["ink"], colors["mat"]
    blue, yellow, mint = fill["blue"], fill["gold"], fill["mint"]

    def paint(color, *lines):
        return f'<g fill="{color}">' + ''.join(map(path, lines)) + '</g>'

    def dot(x,y,r,c=ink):
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="none"/>'

    def oval(x,y,a,b,c):
        return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" stroke="none"/>'

    def fine(*lines):
        return '<g stroke-width="1.9">' + ''.join(map(path,lines)) + '</g>'

    def plant():
        return (paint(mint,"M-4 2C-63-5-52-36-43-34Q-21-36-4 2Z",
                      "M-3 6C-42-70-6-74-1-63Q12-48-3 6Z","M-2 1Q8-61 37-48Q54-35-2 1Z",
                      "M1 6Q26-23 47-15Q52 8 1 6Z")
                + fine("M-33-24L-3 3 M-12-50L-3 5 M28-37L-4 4")
                + paint(fill["orange"],"M-31 11L28 10 21 55H-22Z")+rect(-35,5,69,12,4,"mat")
                + fine("M-17 27L-14 44 M-10 28L-9 32"))

    def receipt():
        return (paint("#ffffff","M-109-150L109-150 109 148 97 139 86 148 75 139 64 148 53 139 42 148 31 139 20 148 "
                      "9 139-2 148-13 139-24 148-35 139-46 148-57 139-68 148-79 139-90 148-101 139-109 148Z")
                + fine("M-86-86H86 M-86 58H86")
                + '<g stroke-width="1.4" stroke-dasharray="4 6"><path d="M-86-35H86"/></g>'
                + ''.join(f'<path stroke-width="{size}" d="M{x} 84v25"/>' for x,size in
                          zip(range(-74,76,5),[2,3,1,4,2,2,1,1,3,4,1,2,3,1,4,2,1,3,2,4,3,1,3,1,4,2,1,4,2,2])))

    def queue():
        return (rect(-115,-79,230,158,15,"#fff")
                + rect(-107,-71,214,142,9,"#f3f9fd")
                + paint(blue,"M-107-62Q-107-71-97-71H98Q107-71 107-62V-32H-107Z")
                + fine("M-98-52H-87 M-98-46H-87 M-98-58H-87")
                + dot(90,-52,4,"#36804a")+dot(76,-52,3,"#2682b9")
                + fine("M-77 48L-72 53 M-77 39L-63 53 M83 43L77 49"))

    def hanging():
        return (fine("M0-68V-20")+rect(-12,-22,24,17,4,"mat")
                +paint(yellow,"M-11-7L-42 30H42L12-7Z")
                +path("M-11 31Q0 54 11 31 M-21 43L-26 52 M0 50V59 M21 43L26 52"))

    def register():
        return (paint("#c8cad0","M-31 47L-40 70 40 70 32 47Z")+rect(-92,-70,184,123,10,"#404651")
                +rect(-82,-59,164,100,5,paper)+dot(0,47,2.5,"#b5c7d2")
                +paint("#eceff5","M-82-35H82V-52Q82-59 75-59H-75Q-82-59-82-53Z")
                +dot(-72,-47,3,"#ea654a")+dot(-62,-47,3,"#d78b09")+dot(-52,-47,3,"#439264")
                +fine("M-63-19H-23 M-64-11H-38 M-71 70H69 M-69 74H70"))

    def display():
        # Matte display with a menu strip. The state and order number are separate layers.
        return (frame(248,148,"#2b4964","#fffffe",2.6,4)
                + '<path stroke="none" fill="#d8edff" d="M-121-71H121V-29H-121Z"/>'
                + '<path d="M-122-28H122" stroke="#87a9c5" stroke-width="1.55"/>'
                + '<g stroke="#345574" stroke-width="2.4">'+path("M-105-56H-91 M-105-50H-91 M-105-44H-91")+'</g>')

    def terminal():
        return (frame(216,172,"#464950","#fff",2.6,2)
                + '<path stroke="none" fill="#ecedef" d="M-105-83H105V-45H-105Z"/>'
                + '<path stroke="#a3a6aa" stroke-width="1.4" d="M-104-44H104 M-90 11H90"/>')

    def folder():
        return (rect(-93,-80,186,160,8,fill["lilac"])+rect(-83,-89,165,164,7,paper)
                +paint("#efe9ff","M-83-81Q-83-89-75-89H74Q82-89 82-81V-49H-83Z")
                +path("M-57-98V-78 M-33-98V-78 M32-98V-78 M56-98V-78")
                +fine("M-68 26H68 M-68 41H-32 M-68 54H17 M50 41H68 M50 54H68"))

    def marker():
        return (paint("#ffe3df","M-96-18Q-13-19 96-17V17Q-9 16-96 18Z")
                +'<g stroke-width="1.6" stroke="#e78b83">'
                +''.join(path(f"M{x}-16l-14 33") for x in range(-79,93,11))+'</g>')

    def book():
        return (paint(blue,"M-50-58Q-50-66-42-66H47V57H-46Q-52 57-52 49Z")
                +paint(paper,"M-41 42H48L45 57H-41Q-58 50-41 42Z")
                +path("M-36-65V40 M-50 58H49 M-16-41H29 M-16-30H15")
                +paint(yellow,"M-6 50L-6 74 4 68 15 74 15 50Z"))

    def sandwich():
        crust, crumb = "#dfa565", "#fff3cf"
        return (paint(crust, "M-74 9L15-23 76 9V23L-17 52-75 24Z")
                + paint(crumb, "M-74 9L12-18 76 9-17 37Z")
                + paint("#82bd73","M-75 8Q-82-9-60-4L11-24 77-5Q87 9 64 11L48 18Q48 30 28 22L-12 36"
                        "Q-27 40-37 28L-53 21Q-73 27-75 8Z")
                + paint("#f47e68","M-71-4L6-35 76-4V5L-18 29-71 6Z")
                + paint("#ffde69","M-72-7L10-39 74-7 20 23 11 14-38 26Z")
                + paint(crust,"M-75-21L14-47 76-20V-7L-18 19-75-7Z")
                + paint(crumb,"M-75-21L15-52Q22-54 29-49L75-23Q80-19 72-17L-17 5Z")
                + fine("M-17 6V18 M-17 38V50 M-49-20l7 3 M23-31l5 3 M-3-14l7-2"))

    def toast():
        return (paint("#c98344","M-49-9C-93-53-14-75 38-59Q78-46 54-13L57 43Q58 59 42 60L-35 58"
                       "Q-52 57-51 42Z")
                + paint("#ffe2a1","M-39-14Q-61-40-22-49Q0-56 32-47Q58-38 40-16L44 40Q42 48 29 47"
                        "L-29 46Q-40 46-40 37Z")
                + paint("#ffcb44","M-22-5L7-17 26-6V6L-4 18-22 7Z")
                + paint("#fff6bf","M-22-5L7-17 26-6-4 6Z")
                + fine("M-4 6V18 M-30 24l7 3 M19 31l6-3 M24-30l7 2 M-22-29l5-3"))

    def slip():
        teeth = "".join("l-12 -8 -12 8" for _ in range(14))
        return (paint("#fffefb", "M-168-170Q3-169 168-171V165"+teeth+"Z")
                + f'<g stroke="#9e988c" stroke-width="1.6" stroke-dasharray="5 6">'
                  '<path d="M-145 79H145 M-145-93H145"/></g>')

    def quiz_screen():
        return (rect(-191,-131,382,262,19,"#dbe3ed")+rect(-178,-118,356,236,10,"mat")
                + rect(-164,-104,328,42,6,"#e6f2ff")
                + fine("M-151-88h14 M-151-82h14 M-151-76h14")
                + dot(147,-83,4,"#49a481"))

    def handset():
        return (rect(-120,-178,240,356,25,"#dceaf7")+rect(-109,-166,218,332,18,"mat")
                + rect(-31,-154,62,9,4,"ink")
                + rect(-94,-115,188,41,6,"#e6f2ff")+rect(-87,36,174,57,11,"#dff0fc")
                + fine("M-31 149H31"))

    return {
        "bigclock":(38,80,paint("#efcd8c","M-20 76V-34H20V76Z")
                    +paint("#5f8290","M-27-34L-12-55 0-76 12-55 27-34Z")
                    +rect(-26,-33,52,53,2,"#fff5d8")
                    +'<circle r="18.8" cy="-7" fill="white"/>'
                    +fine("M0-20V-7L10-10 M-13 25V72 M-5 25V72 M5 25V72 M13 25V72 M-24 74H25")),
        "boundary":(16,16,'<circle r="13" stroke-width="5" fill="#fff"/>'),
        "eggpack":(84,56,paint("#fffef8","M-75 30L14-50 36-47 76 25 72 39-13 52-75 43Z")
                   +paint("#ffdb65","M-61 36L20-47 27-42-44 39Z","M-27 44L29-41 36-40-10 45Z")
                   +fine("M-75 30L-13 45 76 25 M-13 45V52 M36-47L-13 45")
                   +paint("#fff3c4","M36-47L76 25-13 45Z")),
        "option":(198,45,rect(-193,-35,386,77,16,"shadow")
                  +rect(-193,-40,386,76,16,"mat")+rect(-177,-28,56,52,11,"#e2eefb")),
        "map":(61,51,paint("#ddeed1","M-56-34L-18-46 18-34 56-45V33L18 45-18 33-56 46Z")
               + fine("M-18-46V33 M18-34V45")+paint("#ffcf8a","M-55 8L-30-6 9 14 55-17V-6L10 26-30 6-55 21Z")
               + paint("#e97352","M-13-15A12 12 0 1 1 11-15Q11-8-1 7Q-13-8-13-15Z")+dot(-1,-15,4,"#ffffff")),
        "snapshot":(61,51,rect(-56,-45,112,90,5,"mat")+rect(-46,-35,92,60,2,"#dcecf9")
                    + dot(23,-16,10,"#f7c658")+paint(mint,"M-46 17L-20-15 4 10 20-2 46 18V25H-46Z")),
        "vote":(79,82,paint("#c7e3f9","M-72-16L-52-36H49L72-16V64H-72Z")
                + path("M-72-16H72 M-45-25H42")+paint("#ffffff","M-20-25L-33-65 17-79 31-25Z")
                + f'<g stroke="{colors["mint"]}" stroke-width="5">'+path("M-14-50l9 8 14-20")+'</g>'
                + rect(-40,3,80,43,6,"mat")+fine("M-19 16H22 M-19 30H9")),
        "sandwich":(85,58,sandwich()), "toast":(70,68,toast()), "slip":(172,175,slip()),
        "quizscreen":(195,135,quiz_screen()), "handset":(124,182,handset()),
        "registersheet":(486,170,frame(960,326,"#3a4352",paper,2.3,11)),
        "person":(38,82,figure()), "customer":(38,82,figure()), "barista":(38,82,figure()),
        "display":(128,78,display()), "terminal":(112,91,terminal()),
        "key":(94,29,rect(-91,-26,182,52,5,"#245884")),
        "sleep":(125,75,rect(-121,-26,242,97,1,"#333a42")),
        "lamp_on":(8,8,dot(0,0,6,"#1e8861")),
        "contact":(7,7,dot(0,0,5,"#18713b")),
        "receipt":(113,154,receipt()), "plant":(54,73,plant()), "queue":(118,82,queue()),
        "lamp":(45,72,hanging()), "register":(96,78,register()), "ledger":(97,102,folder()),
        "book":(58,78,book()), "interruption":(99,39,marker()),
        "ring":(95,53,path("M68-29C32-54-77-50-87-7C-96 37-1 51 52 37C103 23 105-32 34-41")),
        "spark":(32,29,path("M-24-4L-13-25 M-12 6L14-15 M-3 18L27 12")),
        "rewind":(43,28,paint(blue,"M1-21L-36 0 1 21Z","M38-21L2 0 38 21Z")),
        "timer":(53,53,'<circle r="49"/>'+path("M-43 0h5 M43 0h-5 M0 43v-5 M0-43v5")),
        "arm":(10,44,path("M0 0V-38")),
        "pin":(14,14,'<circle r="10" fill="currentColor" stroke="#ffffff" stroke-width="3"/>'),
        "notch":(4,10,path("M0-8V8")),
        "off":(82,53,rect(-81,-52,162,91,6,"#343945")),
    }
