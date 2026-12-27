#!/usr/bin/env python3
"""NAL floor plan renderer (v4, Dec 24 2026: nashapts. look, same layout rules; v3.1: door hand, double_doors, angled openings, room sizes, furniture fit guides; plan area shrinks to clear the caption).

Usage:  python3 floorplan_renderer.py spec.json out.png
Needs:  rsvg-convert (librsvg) and the brand fonts. Fonts are fetched from
        github.com/google/fonts into ~/.fonts on first run.

SPEC FORMAT (plan units = any consistent unit, roughly feet; y grows DOWN)
{
  "title": "1 Bed · 1 Bath",            # heading
  "sub":   "About 790 sq ft",           # subline (round Sq Ft to nearest 10)
  "open":  [[[x,y],...], ...],          # open living polygons (living/kitchen/dining/hall), any shape incl. angles
  "rooms": [{"poly":[[x,y],...] | "rect":[x0,y0,x1,y1], "kind":"room|wet|outdoor"}],
           # room = bedrooms/dens (white), wet = baths/closets/utility (gray), outdoor = balcony/patio (light gray, dashed)
  "ground": [{"rect":[x0,y0,x1,y1] | "poly":[[x,y],...], "label":"Gravel", "at":[x,y]}],
           # gravel, turf or planted parts of a balcony/patio: drawn with a pebble texture; furniture goes only on the paved part
  "walls": [[x0,y0,x1,y1], ...],        # extra interior wall lines (6px)
  "fixtures": [{"type": T, "rect":[x0,y0,x1,y1], "wall":"n|e|s|w"}],
           # an island or counter may carry "poly" (with its bounding "rect") when it is angled
           # T: counter, island, fridge, sink, range, tub, shower, toilet, vanity, wh (water heater), wd (washer/dryer), rod
           # "wall" = which side is against the wall (toilet tank, vanity basin offset)
  "doors":  [{"hinge":[x,y], "len":L, "wall":"h|v", "swing":1|-1, "hand":"left|right", "bg":"room|wet"}],
           # h = door in a horizontal wall; leaf swings toward +y (swing 1) or -y. v = vertical wall, toward +x / -x.
           # hand left (default) = opening runs +x (h) / +y (v) from the hinge; right = opening runs -x / -y (hinge on the far jamb)
  "double_doors":[{"wall":"h|v", "at":c, "from":a, "to":b, "swing":1|-1, "bg":"room"}],
           # paired doors (French/balcony): two half-width leaves hinged on each jamb, swinging apart in mirror image
  "bifolds":[{"wall":"h|v", "at":c, "from":a, "to":b, "side":1|-1, "bg":"wet|room"}],
  "sliders":[{"wall":"h|v", "at":c, "from":a, "to":b}],
  "windows":[{"wall":"h|v", "at":c, "from":a, "to":b}],
  "openings_a":[{"type":"window|slider|door", "line":[x1,y1,x2,y2]}],   # window, sliding or hinged door on an ANGLED wall segment (door: "swing" 1|-1, "hand" left|right)
  "entry":  {"at":[x,y], "dir":"s|n|e|w"},   # pink arrow pointing INTO the unit, placed outside the wall
  "labels": [[x, y, "Text", size], ...],     # size 15-34; use "\n" for 2 lines; "Cl." for small closets
  "sizes":  [[x, y, "~18' × 11'"], ...],     # approximate room size under a label (small grey text); put y ~70 plan units below the label
  "furniture": [{"rect":[x0,y0,x1,y1] | "poly":[[x,y],...], "pillows":[[x0,y0,x1,y1],...], "lines":[[x1,y1,x2,y2],...],
                 "label":"KING", "dims":"76\" × 80\"", "at":[x,y]}],
           # fit guides at TRUE scale (plan units per inch = feet-scale / 12): pink dashed outline, label + size in pink.
           # "pillows" = small rounded rects (bed pillows, chairs); "lines" = dashed detail lines (headboard, sofa back).
           # When any furniture is present the renderer adds the caption "Dashed furniture drawn to scale (standard sizes) to show what fits".
  "notes":  [{"text":"Line one\nline two", "to":[x,y], "side":"left|right", "y":planY}],
  "margin": [left, right]                    # optional extra plan-unit margin for notes (default auto)
}
Rules baked in: no community name/logo anywhere, footer "Layout for illustration; approximate", nashapts. mark.
"""
import json, math, os, subprocess, sys, urllib.request

# nashapts. brand (Dec 2026): charcoal lines, white rooms, pastel pink accents with charcoal words, Manrope
INK = "#1F2022"; MUTED = "#63615F"; BG = "#F4F2F0"; PINK = "#F8CBD8"
ROOM = "#FFFFFF"; WET = "#E9E6E3"; OUT = "#F4F2F0"
W = H = 1080
# nashapts. wordmark as outlines, its dot is the little apartment (brand-directions/logo-building/logo.py)
LOGO = "M438 0V-255Q438 -273.5 436 -302.2Q434 -331 423.5 -360Q413 -389 389.2 -408.5Q365.5 -428 322 -428Q304.5 -428 284.5 -422.5Q264.5 -417 247 -401.2Q229.5 -385.5 218.2 -355Q207 -324.5 207 -274L129 -311Q129 -375 155 -431Q181 -487 233.2 -521.5Q285.5 -556 365 -556Q428.5 -556 468.5 -534.5Q508.5 -513 530.8 -480Q553 -447 562.5 -411.2Q572 -375.5 574 -346Q576 -316.5 576 -303V0ZM69 0V-540H190V-361H207V0ZM806 15Q748 15 707.8 -7.2Q667.5 -29.5 646.8 -66.8Q626 -104 626 -149Q626 -186.5 637.5 -217.5Q649 -248.5 674.8 -272.2Q700.5 -296 744 -312Q774 -323 815.5 -331.5Q857 -340 909.5 -347.8Q962 -355.5 1025 -365L976 -338Q976 -386 953 -408.5Q930 -431 876 -431Q846 -431 813.5 -416.5Q781 -402 768 -365L645 -404Q665.5 -471 722 -513Q778.5 -555 876 -555Q947.5 -555 1003 -533Q1058.5 -511 1087 -457Q1103 -427 1106 -397Q1109 -367 1109 -330V0H990V-111L1007 -88Q967.5 -33.5 921.8 -9.2Q876 15 806 15ZM835 -92Q872.5 -92 898.2 -105.2Q924 -118.5 939.2 -135.5Q954.5 -152.5 960 -164Q970.5 -186 972.2 -215.2Q974 -244.5 974 -264L1014 -254Q953.5 -244 916 -237.2Q878.5 -230.5 855.5 -225Q832.5 -219.5 815 -213Q795 -205 782.8 -195.8Q770.5 -186.5 764.8 -175.5Q759 -164.5 759 -151Q759 -132.5 768.2 -119.2Q777.5 -106 794.5 -99Q811.5 -92 835 -92ZM1400 15Q1298 15 1235.2 -31.2Q1172.5 -77.5 1159 -162L1298 -183Q1306.5 -145 1335.8 -123.5Q1365 -102 1410 -102Q1447 -102 1467 -116.2Q1487 -130.5 1487 -156Q1487 -172 1479 -181.8Q1471 -191.5 1443.2 -201Q1415.5 -210.5 1357 -226Q1291 -243 1251.5 -264Q1212 -285 1194.5 -314.2Q1177 -343.5 1177 -385Q1177 -437 1203.5 -475.2Q1230 -513.5 1278.2 -534.2Q1326.5 -555 1392 -555Q1455.5 -555 1504.5 -535.5Q1553.5 -516 1583.8 -480Q1614 -444 1621 -395L1482 -370Q1478.5 -400 1456 -417.5Q1433.5 -435 1395 -438Q1357.5 -440.5 1334.8 -428Q1312 -415.5 1312 -392Q1312 -378 1321.8 -368.5Q1331.5 -359 1362.2 -349Q1393 -339 1456 -323Q1517.5 -307 1554.8 -285.8Q1592 -264.5 1609 -234.8Q1626 -205 1626 -163Q1626 -80 1566 -32.5Q1506 15 1400 15ZM2054 0V-255Q2054 -273.5 2052 -302.2Q2050 -331 2039.5 -360Q2029 -389 2005.2 -408.5Q1981.5 -428 1938 -428Q1920.5 -428 1900.5 -422.5Q1880.5 -417 1863 -401.2Q1845.5 -385.5 1834.2 -355Q1823 -324.5 1823 -274L1745 -311Q1745 -375 1771 -431Q1797 -487 1849.2 -521.5Q1901.5 -556 1981 -556Q2044.5 -556 2084.5 -534.5Q2124.5 -513 2146.8 -480Q2169 -447 2178.5 -411.2Q2188 -375.5 2190 -346Q2192 -316.5 2192 -303V0ZM1685 0V-720H1806V-350H1823V0ZM2422 15Q2364 15 2323.8 -7.2Q2283.5 -29.5 2262.8 -66.8Q2242 -104 2242 -149Q2242 -186.5 2253.5 -217.5Q2265 -248.5 2290.8 -272.2Q2316.5 -296 2360 -312Q2390 -323 2431.5 -331.5Q2473 -340 2525.5 -347.8Q2578 -355.5 2641 -365L2592 -338Q2592 -386 2569 -408.5Q2546 -431 2492 -431Q2462 -431 2429.5 -416.5Q2397 -402 2384 -365L2261 -404Q2281.5 -471 2338 -513Q2394.5 -555 2492 -555Q2563.5 -555 2619 -533Q2674.5 -511 2703 -457Q2719 -427 2722 -397Q2725 -367 2725 -330V0H2606V-111L2623 -88Q2583.5 -33.5 2537.8 -9.2Q2492 15 2422 15ZM2451 -92Q2488.5 -92 2514.2 -105.2Q2540 -118.5 2555.2 -135.5Q2570.5 -152.5 2576 -164Q2586.5 -186 2588.2 -215.2Q2590 -244.5 2590 -264L2630 -254Q2569.5 -244 2532 -237.2Q2494.5 -230.5 2471.5 -225Q2448.5 -219.5 2431 -213Q2411 -205 2398.8 -195.8Q2386.5 -186.5 2380.8 -175.5Q2375 -164.5 2375 -151Q2375 -132.5 2384.2 -119.2Q2393.5 -106 2410.5 -99Q2427.5 -92 2451 -92ZM3070 15Q2989.5 15 2935.5 -22.5Q2881.5 -60 2854.2 -124.5Q2827 -189 2827 -270Q2827 -351 2854 -415.5Q2881 -480 2933.5 -517.5Q2986 -555 3063 -555Q3140.5 -555 3198 -518Q3255.5 -481 3287.2 -416.8Q3319 -352.5 3319 -270Q3319 -189 3287.8 -124.5Q3256.5 -60 3200.5 -22.5Q3144.5 15 3070 15ZM2804 240V-540H2924V-170H2941V240ZM3048 -106Q3092 -106 3120 -128Q3148 -150 3161.5 -187.2Q3175 -224.5 3175 -270Q3175 -315 3161 -352.2Q3147 -389.5 3117.8 -411.8Q3088.5 -434 3043 -434Q3000.5 -434 2974.2 -413.5Q2948 -393 2936 -356Q2924 -319 2924 -270Q2924 -221 2936 -184Q2948 -147 2975.2 -126.5Q3002.5 -106 3048 -106ZM3703 0Q3647 10.5 3593.2 9.2Q3539.5 8 3497.2 -9.8Q3455 -27.5 3433 -67Q3413 -104 3412 -142.2Q3411 -180.5 3411 -229V-690H3547V-237Q3547 -205.5 3547.8 -180.2Q3548.5 -155 3558 -140Q3576 -111.5 3615.5 -109Q3655 -106.5 3703 -113ZM3319 -435V-540H3703V-435ZM3984 15Q3882 15 3819.2 -31.2Q3756.5 -77.5 3743 -162L3882 -183Q3890.5 -145 3919.8 -123.5Q3949 -102 3994 -102Q4031 -102 4051 -116.2Q4071 -130.5 4071 -156Q4071 -172 4063 -181.8Q4055 -191.5 4027.2 -201Q3999.5 -210.5 3941 -226Q3875 -243 3835.5 -264Q3796 -285 3778.5 -314.2Q3761 -343.5 3761 -385Q3761 -437 3787.5 -475.2Q3814 -513.5 3862.2 -534.2Q3910.5 -555 3976 -555Q4039.5 -555 4088.5 -535.5Q4137.5 -516 4167.8 -480Q4198 -444 4205 -395L4066 -370Q4062.5 -400 4040 -417.5Q4017.5 -435 3979 -438Q3941.5 -440.5 3918.8 -428Q3896 -415.5 3896 -392Q3896 -378 3905.8 -368.5Q3915.5 -359 3946.2 -349Q3977 -339 4040 -323Q4101.5 -307 4138.8 -285.8Q4176 -264.5 4193 -234.8Q4210 -205 4210 -163Q4210 -80 4150 -32.5Q4090 15 3984 15Z"
DOT = "M4288.0 -375.0h245.0v375.0h-245.0zM4334.5 -326.2h54.0v58.0h-54.0zM4334.5 -217.5h54.0v58.0h-54.0zM4432.5 -326.2h54.0v58.0h-54.0zM4432.5 -217.5h54.0v58.0h-54.0zM4377.5 -108.0h66.0v108.0h-66.0z"
FONTS = {
    "Manrope.ttf": "ofl/manrope/Manrope%5Bwght%5D.ttf",
}

def ensure_fonts():
    d = os.path.expanduser("~/.fonts"); os.makedirs(d, exist_ok=True)
    new = False
    for name, path in FONTS.items():
        p = os.path.join(d, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve("https://raw.githubusercontent.com/google/fonts/main/" + path, p); new = True
    if new:
        subprocess.run(["fc-cache", "-f"], capture_output=True)

def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;")

def bbox(spec):
    xs, ys = [], []
    for poly in spec.get("open", []):
        for x, y in poly: xs.append(x); ys.append(y)
    for r in spec.get("rooms", []):
        pts = r["poly"] if "poly" in r else [(r["rect"][0], r["rect"][1]), (r["rect"][2], r["rect"][3])]
        for x, y in pts: xs.append(x); ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)

def render_svg(spec):
    x0, y0, x1, y1 = bbox(spec)
    notes = spec.get("notes", [])
    ml, mr = spec.get("margin", [None, None]) if spec.get("margin") else (None, None)
    span = max(x1 - x0, y1 - y0)
    if ml is None: ml = span * 0.26 if any(n.get("side") == "left" for n in notes) else span * 0.03
    if mr is None: mr = span * 0.26 if any(n.get("side") == "right" for n in notes) else span * 0.03
    ex0, ey0, ex1, ey1 = x0 - ml, y0 - span * 0.03, x1 + mr, y1 + span * 0.08
    ax0, ay0, ax1, ay1 = 70, 245, 1010, 915
    if spec.get("caption") or spec.get("furniture"): ay1 = 885  # leave room for an ENTRY label above the furniture caption
    s = min((ax1 - ax0) / (ex1 - ex0), (ay1 - ay0) / (ey1 - ey0))
    ox = ax0 + ((ax1 - ax0) - (ex1 - ex0) * s) / 2 - ex0 * s
    oy = ay0 + ((ay1 - ay0) - (ey1 - ey0) * s) / 2 - ey0 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    o = []
    bgc = {"room": ROOM, "wet": WET, "outdoor": OUT}

    def poly_svg(pts, fill, dash=False, sw=9):
        d = " ".join("%.1f,%.1f" % P(x, y) for x, y in pts)
        da = ' stroke-dasharray="14 10"' if dash else ""
        o.append(f'<polygon points="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="miter"{da}/>')
    def rect(r, fill="none", rx=0, sw=3):
        a, b = P(r[0], r[1]); c, d = P(r[2], r[3])
        o.append(f'<rect x="{min(a,c):.1f}" y="{min(b,d):.1f}" width="{abs(c-a):.1f}" height="{abs(d-b):.1f}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>')
    def line(xa, ya, xb, yb, col=INK, sw=3, dash=None):
        a, b = P(xa, ya); c, d = P(xb, yb)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{col}" stroke-width="{sw}"{da}/>')
    def seg(wall, at, a, b):
        return (a, at, b, at) if wall == "h" else (at, a, at, b)

    # 1 shapes
    for poly in spec.get("open", []):
        poly_svg(poly, ROOM)
    for r in spec.get("rooms", []):
        pts = r["poly"] if "poly" in r else [(r["rect"][0], r["rect"][1]), (r["rect"][2], r["rect"][1]), (r["rect"][2], r["rect"][3]), (r["rect"][0], r["rect"][3])]
        poly_svg(pts, bgc.get(r.get("kind", "room"), ROOM), dash=r.get("kind") == "outdoor")
    # 1b ground: gravel, turf or planted parts of an outdoor area (pebble texture)
    grounds = spec.get("ground", [])
    if grounds:
        peb = [(8,7,5,3.6,20),(22,5,4.4,3.4,-25),(35,9,5,3.8,10),(4,20,4,3.2,-15),(16,18,5.2,4,35),(29,21,4.6,3.4,-10),(40,23,3.8,3,30),(9,32,5,3.6,-30),(22,33,4.4,3.6,15),(35,35,5,3.6,-20)]
        o.append('<defs><pattern id="gravel" width="44" height="41" patternUnits="userSpaceOnUse"><rect width="44" height="41" fill="#D9D5D1"/>' + "".join(f'<ellipse cx="{a}" cy="{b}" rx="{c}" ry="{d}" transform="rotate({e} {a} {b})" fill="{BG}" stroke="#A19C98" stroke-width="1"/>' for a, b, c, d, e in peb) + '</pattern></defs>')
        for g in grounds:
            q = g.get("rect"); pts = g["poly"] if "poly" in g else [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])]
            d = " ".join("%.1f,%.1f" % P(x, y) for x, y in pts)
            o.append(f'<polygon points="{d}" fill="url(#gravel)" stroke="{MUTED}" stroke-width="2"/>')
        # wall lines go back on top of the texture
        for poly in spec.get("open", []): poly_svg(poly, "none")
        for r in spec.get("rooms", []):
            q = r.get("rect"); pts = r["poly"] if "poly" in r else [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])]
            poly_svg(pts, "none", dash=r.get("kind") == "outdoor")
    for w_ in spec.get("walls", []):
        line(*w_, sw=6)

    # 2 fixtures
    for f in spec.get("fixtures", []):
        t, r = f["type"], f["rect"]; wall = f.get("wall", "s")
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; wdt, hgt = abs(r[2] - r[0]), abs(r[3] - r[1])
        if t in ("counter", "island"):
            if f.get("poly"): poly_svg(f["poly"], WET, sw=3)  # an angled island or counter
            else: rect(r, WET)
        elif t == "fridge":
            rect(r, ROOM)
        elif t == "sink":
            rect(r, rx=5)
        elif t == "range":
            rect(r, ROOM)
            for fx in (0.3, 0.7):
                for fy in (0.3, 0.7):
                    a, b = P(r[0] + wdt * fx, r[1] + hgt * fy)
                    o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{min(wdt,hgt)*0.15*s:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
        elif t in ("tub", "shower"):
            rect(r, ROOM, rx=8)
            if t == "tub":
                pad = min(wdt, hgt) * 0.14
                rect((r[0] + pad, r[1] + pad, r[2] - pad, r[3] - pad), rx=14, sw=2)
            else:
                line(r[0], r[1], r[2], r[3], sw=1.5); line(r[0], r[3], r[2], r[1], sw=1.5)
        elif t == "toilet":
            # tank against `wall`, bowl toward the room
            if wall in ("n", "s"):
                ty = r[1] if wall == "n" else r[3] - hgt * 0.28
                rect((r[0], ty, r[2], ty + hgt * 0.28), ROOM, sw=2)
                by = r[1] + hgt * 0.62 if wall == "n" else r[1] + hgt * 0.38
                a, b = P(cx, by); o.append(f'<ellipse cx="{a:.1f}" cy="{b:.1f}" rx="{wdt*0.38*s:.1f}" ry="{hgt*0.34*s:.1f}" fill="{ROOM}" stroke="{INK}" stroke-width="2"/>')
            else:
                tx = r[0] if wall == "w" else r[2] - wdt * 0.28
                rect((tx, r[1], tx + wdt * 0.28, r[3]), ROOM, sw=2)
                bx = r[0] + wdt * 0.62 if wall == "w" else r[0] + wdt * 0.38
                a, b = P(bx, cy); o.append(f'<ellipse cx="{a:.1f}" cy="{b:.1f}" rx="{wdt*0.34*s:.1f}" ry="{hgt*0.38*s:.1f}" fill="{ROOM}" stroke="{INK}" stroke-width="2"/>')
        elif t == "vanity":
            rect(r, ROOM)
            a, b = P(cx, cy); o.append(f'<ellipse cx="{a:.1f}" cy="{b:.1f}" rx="{min(wdt,hgt*1.6)*0.3*s:.1f}" ry="{min(hgt,wdt*1.6)*0.28*s:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
        elif t == "wh":
            a, b = P(cx, cy); o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{min(wdt,hgt)*0.45*s:.1f}" fill="{ROOM}" stroke="{INK}" stroke-width="3"/>')
        elif t == "wd":
            rect(r, ROOM)
            for k in (0, 1):
                if wdt >= hgt:
                    c = (r[0] + wdt * (0.25 + 0.5 * k), cy); rr = min(wdt / 2, hgt) * 0.3
                else:
                    c = (cx, r[1] + hgt * (0.25 + 0.5 * k)); rr = min(wdt, hgt / 2) * 0.3
                a, b = P(*c); o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{rr*s:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
        elif t == "rod":
            line(r[0], r[1], r[2], r[3], sw=2, dash="3 4")

    # 3 openings
    def gap(wall, at, a, b, col):
        line(*seg(wall, at, a, b), col=col, sw=12)
    for w_ in spec.get("windows", []):
        gap(w_["wall"], w_["at"], w_["from"], w_["to"], ROOM)
        for off in (-4, 0, 4):
            xa, ya, xb, yb = seg(w_["wall"], w_["at"], w_["from"], w_["to"])
            a, b = P(xa, ya); c, d = P(xb, yb)
            if w_["wall"] == "h": b += off; d += off
            else: a += off; c += off
            o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{INK}" stroke-width="1.6"/>')
    for sl in spec.get("sliders", []):
        gap(sl["wall"], sl["at"], sl["from"], sl["to"], ROOM)
        a_, b_ = sl["from"], sl["to"]; mid = (a_ + b_) / 2; ov = (b_ - a_) * 0.07; dd = 0.25
        for (p, q, off) in ((a_, mid + ov, -dd), (mid - ov, b_, dd)):
            line(*seg(sl["wall"], sl["at"] + off, p, q), sw=3.5)
    for bf in spec.get("bifolds", []):
        gap(bf["wall"], bf["at"], bf["from"], bf["to"], bgc.get(bf.get("bg", "wet"), WET))
        xa, ya, xb, yb = seg(bf["wall"], bf["at"], bf["from"], bf["to"])
        a, b = P(xa, ya); c, d = P(xb, yb); k = bf.get("side", 1) * abs((bf["to"] - bf["from"])) * 0.25 * s
        if bf["wall"] == "v": o.append(f'<polyline points="{a:.1f},{b:.1f} {a+k:.1f},{(b+d)/2:.1f} {c:.1f},{d:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
        else: o.append(f'<polyline points="{a:.1f},{b:.1f} {(a+c)/2:.1f},{b+k:.1f} {c:.1f},{d:.1f}" fill="none" stroke="{INK}" stroke-width="2"/>')
    def door(hx, hy, L, wall, sw_, hand, col):
        # hand "left" (default): door opening runs +x/+y from the hinge; "right": runs -x/-y (hinge on the other jamb)
        d_ = -1 if hand == "right" else 1
        if wall == "h":
            gap("h", hy, min(hx, hx + d_ * L), max(hx, hx + d_ * L), col)
            a, b = P(hx, hy); c, _ = P(hx + d_ * L, hy); ex, ey = P(hx, hy + sw_ * L); sweep = 1 if sw_ * d_ > 0 else 0; start = (c, b)
        else:
            gap("v", hx, min(hy, hy + d_ * L), max(hy, hy + d_ * L), col)
            a, b = P(hx, hy); _, d = P(hx, hy + d_ * L); ex, ey = P(hx + sw_ * L, hy); sweep = 0 if sw_ * d_ > 0 else 1; start = (a, d)
        o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="3"/>')
        o.append(f'<path d="M{start[0]:.1f},{start[1]:.1f} A{L*s:.1f},{L*s:.1f} 0 0 {sweep} {ex:.1f},{ey:.1f}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>')
    for dr in spec.get("doors", []):
        hx, hy = dr["hinge"]
        door(hx, hy, dr["len"], dr["wall"], dr.get("swing", 1), dr.get("hand", "left"), bgc.get(dr.get("bg", "room"), ROOM))
    for dd in spec.get("double_doors", []):
        # paired doors: hinges on both jambs, leaves swing apart (mirror images), each half the opening
        a_, b_ = sorted((dd["from"], dd["to"])); half = (b_ - a_) / 2; sw_ = dd.get("swing", 1)
        col = bgc.get(dd.get("bg", "room"), ROOM)
        if dd["wall"] == "h":
            door(a_, dd["at"], half, "h", sw_, "left", col); door(b_, dd["at"], half, "h", sw_, "right", col)
        else:
            door(dd["at"], a_, half, "v", sw_, "left", col); door(dd["at"], b_, half, "v", sw_, "right", col)

    # 3b angled openings: windows/sliders on any straight wall segment
    for op in spec.get("openings_a", []):
        x1, y1, x2, y2 = op["line"]; L_ = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L_, (y2 - y1) / L_; nx, ny = -uy, ux
        a, b = P(x1, y1); c, d = P(x2, y2)
        o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{ROOM}" stroke-width="12"/>')
        if op.get("type") == "door":
            # hinged at the first point of "line" (hand "right": at the second), swing 1 = toward the line's (-uy, ux) side
            k_ = op.get("swing", 1); r_ = L_ * s
            if op.get("hand") == "right": h_, f_ = (c, d), (a, b)
            else: h_, f_ = (a, b), (c, d)
            ex, ey = h_[0] + nx * k_ * r_, h_[1] + ny * k_ * r_
            sweep = 1 if (k_ > 0) != (op.get("hand") == "right") else 0
            o.append(f'<line x1="{h_[0]:.1f}" y1="{h_[1]:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="3"/>')
            o.append(f'<path d="M{f_[0]:.1f},{f_[1]:.1f} A{r_:.1f},{r_:.1f} 0 0 {sweep} {ex:.1f},{ey:.1f}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="6 5"/>')
        elif op.get("type") == "window":
            for off in (-4, 0, 4):
                o.append(f'<line x1="{a+nx*off:.1f}" y1="{b+ny*off:.1f}" x2="{c+nx*off:.1f}" y2="{d+ny*off:.1f}" stroke="{INK}" stroke-width="1.6"/>')
        else:
            mid = L_ / 2; ov = L_ * 0.07
            for (p_, q_, off) in ((0, mid + ov, -3), (mid - ov, L_, 3)):
                sa, sb = P(x1 + ux * p_, y1 + uy * p_); ea, eb = P(x1 + ux * q_, y1 + uy * q_)
                o.append(f'<line x1="{sa+nx*off:.1f}" y1="{sb+ny*off:.1f}" x2="{ea+nx*off:.1f}" y2="{eb+ny*off:.1f}" stroke="{INK}" stroke-width="3.5"/>')

    # 3c furniture fit guides: pink dashed outlines at true scale
    for fu in spec.get("furniture", []):
        pts = fu["poly"] if "poly" in fu else [(fu["rect"][0], fu["rect"][1]), (fu["rect"][2], fu["rect"][1]), (fu["rect"][2], fu["rect"][3]), (fu["rect"][0], fu["rect"][3])]
        d = " ".join("%.1f,%.1f" % P(x, y) for x, y in pts)
        o.append(f'<polygon points="{d}" fill="{PINK}" fill-opacity="0.55" stroke="{INK}" stroke-width="1.8" stroke-dasharray="7 5" stroke-linejoin="round"/>')
        for ln_ in fu.get("lines", []):
            a, b = P(ln_[0], ln_[1]); c, e = P(ln_[2], ln_[3])
            o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{e:.1f}" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>')
        for pr in fu.get("pillows", []):
            a, b = P(pr[0], pr[1]); c, e = P(pr[2], pr[3])
            o.append(f'<rect x="{min(a,c):.1f}" y="{min(b,e):.1f}" width="{abs(c-a):.1f}" height="{abs(e-b):.1f}" rx="5" fill="{ROOM}" fill-opacity="0.7" stroke="{INK}" stroke-width="1.4"/>')
        if fu.get("at"):
            px, py = P(*fu["at"])
            o.append(f'<text x="{px:.1f}" y="{py:.1f}" font-family="Manrope" font-weight="700" font-size="15" letter-spacing="1.5" fill="{INK}" text-anchor="middle">{esc(fu.get("label",""))}</text>')
            if fu.get("dims"):
                o.append(f'<text x="{px:.1f}" y="{py+19:.1f}" font-family="Manrope" font-weight="500" font-size="15" fill="{INK}" text-anchor="middle">{esc(fu["dims"])}</text>')
    cap = spec.get("caption") or ("Dashed furniture drawn to scale (standard sizes) to show what fits" if spec.get("furniture") else "")
    if cap:
        o.append(f'<text x="540" y="944" font-family="Manrope" font-weight="500" font-size="17" fill="{MUTED}" text-anchor="middle">{esc(cap)}</text>')

    # 4 entry
    en = spec.get("entry")
    if en:
        x, y = P(*en["at"]); dr = en.get("dir", "n")
        v = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}[dr]  # direction the arrow points (into the unit)
        bx, by = x - v[0] * 34, y - v[1] * 34; tx, ty = x - v[0] * 12, y - v[1] * 12
        px, py = -v[1], v[0]
        o.append(f'<polygon points="{bx+px*16:.1f},{by+py*16:.1f} {bx-px*16:.1f},{by-py*16:.1f} {tx:.1f},{ty:.1f}" fill="{INK}"/>')
        lx, ly = x - v[0] * (54 if dr in ("n", "s") else 92), y - v[1] * 54
        o.append(f'<rect x="{lx-52:.1f}" y="{ly-15:.1f}" width="104" height="30" rx="15" fill="{PINK}"/>')
        o.append(f'<text x="{lx+1:.1f}" y="{ly+6.5:.1f}" font-family="Manrope" font-weight="800" font-size="18" letter-spacing="2" fill="{INK}" text-anchor="middle">ENTRY</text>')

    # 5 labels
    for x, y, t, size in spec.get("labels", []):
        px, py = P(x, y); lines = str(t).split("\n")
        for i, ln in enumerate(lines):
            yy = py + size * 0.35 + (i - (len(lines) - 1) / 2) * size * 1.2
            o.append(f'<text x="{px:.1f}" y="{yy:.1f}" font-family="Manrope" font-weight="700" font-size="{size}" letter-spacing="{size*0.03:.1f}" fill="{INK}" text-anchor="middle">{esc(ln.upper())}</text>')

    for g in grounds:
        if g.get("label") and g.get("at"):
            px, py = P(*g["at"]); t = esc(str(g["label"]).upper()); w_ = len(t) * 12 + 22
            o.append(f'<rect x="{px-w_/2:.1f}" y="{py-14:.1f}" width="{w_}" height="28" rx="14" fill="{BG}"/>')
            o.append(f'<text x="{px:.1f}" y="{py+5.5:.1f}" font-family="Manrope" font-weight="700" font-size="15" letter-spacing="1" fill="{INK}" text-anchor="middle">{t}</text>')

    # 5b approximate room sizes
    for x, y, tx in spec.get("sizes", []):
        px, py = P(x, y)
        o.append(f'<text x="{px:.1f}" y="{py+6:.1f}" font-family="Manrope" font-weight="500" font-size="17" fill="{MUTED}" text-anchor="middle">{esc(tx)}</text>')

    # 6 notes (Manrope + charcoal pointers with a pink dot) in the side margins
    bx0_, _, bx1_, _ = bbox(spec); lx_, _ = P(bx0_, 0); rx_, _ = P(bx1_, 0)   # fresh box: x0/x1 are reused by the angled openings above
    for n in notes:
        side = n.get("side", "right"); lines = n["text"].split("\n")
        tx = lx_ - 22 if side == "left" else rx_ + 26; anchor = "end" if side == "left" else "start"
        ty = P(0, n.get("y", n["to"][1]))[1]
        for i, ln in enumerate(lines):
            o.append(f'<text x="{tx:.1f}" y="{ty + i*32:.1f}" font-family="Manrope" font-weight="700" font-size="25" letter-spacing="-0.5" fill="{INK}" text-anchor="{anchor}">{esc(ln)}</text>')
        ex, ey = P(*n["to"]); sx = tx + (9 if side == "left" else -9); sy = ty + (len(lines) - 1) * 16 - 8
        o.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="2.5" stroke-linecap="round"/>')
        o.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="7" fill="{PINK}" stroke="{INK}" stroke-width="2.5"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect x="0" y="0" width="{W}" height="14" fill="{PINK}"/>
<text x="87" y="118" font-family="Manrope" font-weight="700" font-size="70" letter-spacing="-2" word-spacing="4" fill="{INK}">{esc(spec["title"])}</text>
<text x="90" y="178" font-family="Manrope" font-weight="500" font-size="34" letter-spacing="-0.5" fill="{MUTED}">{esc(spec["sub"])}</text>
{"".join(o)}
<rect x="0" y="960" width="{W}" height="120" fill="{PINK}"/>
<text x="90" y="1029" font-family="Manrope" font-weight="500" font-size="24" fill="{INK}">Layout for illustration; approximate</text>
<g transform="translate(788.55 1022) scale(0.044)"><path fill="{INK}" d="{LOGO}"/><path fill="{INK}" fill-rule="evenodd" d="{DOT}"/></g>
<text x="988" y="1051" font-family="Manrope" font-weight="600" font-size="15" fill="{INK}" text-anchor="end">Nashville Apartment Locators</text>
</svg>'''

def render(spec, out_png):
    ensure_fonts()
    svg_path = out_png.rsplit(".", 1)[0] + ".svg"
    open(svg_path, "w").write(render_svg(spec))
    subprocess.run(["rsvg-convert", "-w", "1080", svg_path, "-o", out_png], check=True)
    return out_png

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    print(render(spec, sys.argv[2]))
