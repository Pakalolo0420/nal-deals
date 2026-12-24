// NAL floor plan renderer, JS port of floorplan_renderer.py render_svg() (same spec format, same SVG).
// Usage: node render_svg.js specs\<recId>.json svg\<recId>.svg   (then svg2png.ps1 makes the PNG with Edge)
const fs = require('fs');
const INK = "#1F2022", MUTED = "#63615F", BG = "#F4F2F0", PINK = "#F8CBD8"; // nashapts. look, v4 (Dec 24 2026)
const LOGO = "M438 0V-255Q438 -273.5 436 -302.2Q434 -331 423.5 -360Q413 -389 389.2 -408.5Q365.5 -428 322 -428Q304.5 -428 284.5 -422.5Q264.5 -417 247 -401.2Q229.5 -385.5 218.2 -355Q207 -324.5 207 -274L129 -311Q129 -375 155 -431Q181 -487 233.2 -521.5Q285.5 -556 365 -556Q428.5 -556 468.5 -534.5Q508.5 -513 530.8 -480Q553 -447 562.5 -411.2Q572 -375.5 574 -346Q576 -316.5 576 -303V0ZM69 0V-540H190V-361H207V0ZM806 15Q748 15 707.8 -7.2Q667.5 -29.5 646.8 -66.8Q626 -104 626 -149Q626 -186.5 637.5 -217.5Q649 -248.5 674.8 -272.2Q700.5 -296 744 -312Q774 -323 815.5 -331.5Q857 -340 909.5 -347.8Q962 -355.5 1025 -365L976 -338Q976 -386 953 -408.5Q930 -431 876 -431Q846 -431 813.5 -416.5Q781 -402 768 -365L645 -404Q665.5 -471 722 -513Q778.5 -555 876 -555Q947.5 -555 1003 -533Q1058.5 -511 1087 -457Q1103 -427 1106 -397Q1109 -367 1109 -330V0H990V-111L1007 -88Q967.5 -33.5 921.8 -9.2Q876 15 806 15ZM835 -92Q872.5 -92 898.2 -105.2Q924 -118.5 939.2 -135.5Q954.5 -152.5 960 -164Q970.5 -186 972.2 -215.2Q974 -244.5 974 -264L1014 -254Q953.5 -244 916 -237.2Q878.5 -230.5 855.5 -225Q832.5 -219.5 815 -213Q795 -205 782.8 -195.8Q770.5 -186.5 764.8 -175.5Q759 -164.5 759 -151Q759 -132.5 768.2 -119.2Q777.5 -106 794.5 -99Q811.5 -92 835 -92ZM1400 15Q1298 15 1235.2 -31.2Q1172.5 -77.5 1159 -162L1298 -183Q1306.5 -145 1335.8 -123.5Q1365 -102 1410 -102Q1447 -102 1467 -116.2Q1487 -130.5 1487 -156Q1487 -172 1479 -181.8Q1471 -191.5 1443.2 -201Q1415.5 -210.5 1357 -226Q1291 -243 1251.5 -264Q1212 -285 1194.5 -314.2Q1177 -343.5 1177 -385Q1177 -437 1203.5 -475.2Q1230 -513.5 1278.2 -534.2Q1326.5 -555 1392 -555Q1455.5 -555 1504.5 -535.5Q1553.5 -516 1583.8 -480Q1614 -444 1621 -395L1482 -370Q1478.5 -400 1456 -417.5Q1433.5 -435 1395 -438Q1357.5 -440.5 1334.8 -428Q1312 -415.5 1312 -392Q1312 -378 1321.8 -368.5Q1331.5 -359 1362.2 -349Q1393 -339 1456 -323Q1517.5 -307 1554.8 -285.8Q1592 -264.5 1609 -234.8Q1626 -205 1626 -163Q1626 -80 1566 -32.5Q1506 15 1400 15ZM2054 0V-255Q2054 -273.5 2052 -302.2Q2050 -331 2039.5 -360Q2029 -389 2005.2 -408.5Q1981.5 -428 1938 -428Q1920.5 -428 1900.5 -422.5Q1880.5 -417 1863 -401.2Q1845.5 -385.5 1834.2 -355Q1823 -324.5 1823 -274L1745 -311Q1745 -375 1771 -431Q1797 -487 1849.2 -521.5Q1901.5 -556 1981 -556Q2044.5 -556 2084.5 -534.5Q2124.5 -513 2146.8 -480Q2169 -447 2178.5 -411.2Q2188 -375.5 2190 -346Q2192 -316.5 2192 -303V0ZM1685 0V-720H1806V-350H1823V0ZM2422 15Q2364 15 2323.8 -7.2Q2283.5 -29.5 2262.8 -66.8Q2242 -104 2242 -149Q2242 -186.5 2253.5 -217.5Q2265 -248.5 2290.8 -272.2Q2316.5 -296 2360 -312Q2390 -323 2431.5 -331.5Q2473 -340 2525.5 -347.8Q2578 -355.5 2641 -365L2592 -338Q2592 -386 2569 -408.5Q2546 -431 2492 -431Q2462 -431 2429.5 -416.5Q2397 -402 2384 -365L2261 -404Q2281.5 -471 2338 -513Q2394.5 -555 2492 -555Q2563.5 -555 2619 -533Q2674.5 -511 2703 -457Q2719 -427 2722 -397Q2725 -367 2725 -330V0H2606V-111L2623 -88Q2583.5 -33.5 2537.8 -9.2Q2492 15 2422 15ZM2451 -92Q2488.5 -92 2514.2 -105.2Q2540 -118.5 2555.2 -135.5Q2570.5 -152.5 2576 -164Q2586.5 -186 2588.2 -215.2Q2590 -244.5 2590 -264L2630 -254Q2569.5 -244 2532 -237.2Q2494.5 -230.5 2471.5 -225Q2448.5 -219.5 2431 -213Q2411 -205 2398.8 -195.8Q2386.5 -186.5 2380.8 -175.5Q2375 -164.5 2375 -151Q2375 -132.5 2384.2 -119.2Q2393.5 -106 2410.5 -99Q2427.5 -92 2451 -92ZM3070 15Q2989.5 15 2935.5 -22.5Q2881.5 -60 2854.2 -124.5Q2827 -189 2827 -270Q2827 -351 2854 -415.5Q2881 -480 2933.5 -517.5Q2986 -555 3063 -555Q3140.5 -555 3198 -518Q3255.5 -481 3287.2 -416.8Q3319 -352.5 3319 -270Q3319 -189 3287.8 -124.5Q3256.5 -60 3200.5 -22.5Q3144.5 15 3070 15ZM2804 240V-540H2924V-170H2941V240ZM3048 -106Q3092 -106 3120 -128Q3148 -150 3161.5 -187.2Q3175 -224.5 3175 -270Q3175 -315 3161 -352.2Q3147 -389.5 3117.8 -411.8Q3088.5 -434 3043 -434Q3000.5 -434 2974.2 -413.5Q2948 -393 2936 -356Q2924 -319 2924 -270Q2924 -221 2936 -184Q2948 -147 2975.2 -126.5Q3002.5 -106 3048 -106ZM3703 0Q3647 10.5 3593.2 9.2Q3539.5 8 3497.2 -9.8Q3455 -27.5 3433 -67Q3413 -104 3412 -142.2Q3411 -180.5 3411 -229V-690H3547V-237Q3547 -205.5 3547.8 -180.2Q3548.5 -155 3558 -140Q3576 -111.5 3615.5 -109Q3655 -106.5 3703 -113ZM3319 -435V-540H3703V-435ZM3984 15Q3882 15 3819.2 -31.2Q3756.5 -77.5 3743 -162L3882 -183Q3890.5 -145 3919.8 -123.5Q3949 -102 3994 -102Q4031 -102 4051 -116.2Q4071 -130.5 4071 -156Q4071 -172 4063 -181.8Q4055 -191.5 4027.2 -201Q3999.5 -210.5 3941 -226Q3875 -243 3835.5 -264Q3796 -285 3778.5 -314.2Q3761 -343.5 3761 -385Q3761 -437 3787.5 -475.2Q3814 -513.5 3862.2 -534.2Q3910.5 -555 3976 -555Q4039.5 -555 4088.5 -535.5Q4137.5 -516 4167.8 -480Q4198 -444 4205 -395L4066 -370Q4062.5 -400 4040 -417.5Q4017.5 -435 3979 -438Q3941.5 -440.5 3918.8 -428Q3896 -415.5 3896 -392Q3896 -378 3905.8 -368.5Q3915.5 -359 3946.2 -349Q3977 -339 4040 -323Q4101.5 -307 4138.8 -285.8Q4176 -264.5 4193 -234.8Q4210 -205 4210 -163Q4210 -80 4150 -32.5Q4090 15 3984 15Z";
const DOT = "M4288.0 -375.0h245.0v375.0h-245.0zM4334.5 -326.2h54.0v58.0h-54.0zM4334.5 -217.5h54.0v58.0h-54.0zM4432.5 -326.2h54.0v58.0h-54.0zM4432.5 -217.5h54.0v58.0h-54.0zM4377.5 -108.0h66.0v108.0h-66.0z";
const ROOM = "#FFFFFF", WET = "#E9E6E3", OUT = "#F4F2F0", W = 1080, H = 1080;
const f1 = v => (Math.round(v * 10) / 10).toFixed(1);
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
function bbox(spec) {
  const xs = [], ys = [];
  for (const poly of spec.open || []) for (const [x, y] of poly) { xs.push(x); ys.push(y); }
  for (const r of spec.rooms || []) {
    const pts = r.poly ? r.poly : [[r.rect[0], r.rect[1]], [r.rect[2], r.rect[3]]];
    for (const [x, y] of pts) { xs.push(x); ys.push(y); }
  }
  return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
}
function renderSvg(spec) {
  const [x0, y0, x1, y1] = bbox(spec);
  const notes = spec.notes || [];
  let ml = null, mr = null;
  if (spec.margin) { ml = spec.margin[0]; mr = spec.margin[1]; }
  const span = Math.max(x1 - x0, y1 - y0);
  if (ml == null) ml = notes.some(n => n.side === "left") ? span * 0.26 : span * 0.03;
  if (mr == null) mr = notes.some(n => n.side === "right") ? span * 0.26 : span * 0.03;
  const ex0 = x0 - ml, ey0 = y0 - span * 0.03, ex1 = x1 + mr, ey1 = y1 + span * 0.08;
  const ax0 = 70, ay0 = 245, ax1 = 1010, ay1 = (spec.caption || (spec.furniture && spec.furniture.length)) ? 885 : 915; // room for ENTRY above the furniture caption (v3.1)
  const s = Math.min((ax1 - ax0) / (ex1 - ex0), (ay1 - ay0) / (ey1 - ey0));
  const ox = ax0 + ((ax1 - ax0) - (ex1 - ex0) * s) / 2 - ex0 * s;
  const oy = ay0 + ((ay1 - ay0) - (ey1 - ey0) * s) / 2 - ey0 * s;
  const P = (x, y) => [ox + x * s, oy + y * s];
  const o = [];
  const bgc = { room: ROOM, wet: WET, outdoor: OUT };
  const polySvg = (pts, fill, dash = false, sw = 9) => {
    const d = pts.map(([x, y]) => { const [a, b] = P(x, y); return f1(a) + "," + f1(b); }).join(" ");
    const da = dash ? ' stroke-dasharray="14 10"' : "";
    o.push(`<polygon points="${d}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" stroke-linejoin="miter"${da}/>`);
  };
  const rect = (r, fill = "none", rx = 0, sw = 3) => {
    const [a, b] = P(r[0], r[1]), [c, d] = P(r[2], r[3]);
    o.push(`<rect x="${f1(Math.min(a, c))}" y="${f1(Math.min(b, d))}" width="${f1(Math.abs(c - a))}" height="${f1(Math.abs(d - b))}" rx="${rx}" fill="${fill}" stroke="${INK}" stroke-width="${sw}"/>`);
  };
  const line = (xa, ya, xb, yb, col = INK, sw = 3, dash = null) => {
    const [a, b] = P(xa, ya), [c, d] = P(xb, yb);
    const da = dash ? ` stroke-dasharray="${dash}"` : "";
    o.push(`<line x1="${f1(a)}" y1="${f1(b)}" x2="${f1(c)}" y2="${f1(d)}" stroke="${col}" stroke-width="${sw}"${da}/>`);
  };
  const seg = (wall, at, a, b) => wall === "h" ? [a, at, b, at] : [at, a, at, b];

  for (const poly of spec.open || []) polySvg(poly, ROOM);
  for (const r of spec.rooms || []) {
    const pts = r.poly ? r.poly : [[r.rect[0], r.rect[1]], [r.rect[2], r.rect[1]], [r.rect[2], r.rect[3]], [r.rect[0], r.rect[3]]];
    polySvg(pts, bgc[r.kind || "room"] || ROOM, r.kind === "outdoor");
  }
  for (const w of spec.walls || []) line(w[0], w[1], w[2], w[3], INK, 6);

  for (const f of spec.fixtures || []) {
    const t = f.type, r = f.rect, wall = f.wall || "s";
    const cx = (r[0] + r[2]) / 2, cy = (r[1] + r[3]) / 2, wdt = Math.abs(r[2] - r[0]), hgt = Math.abs(r[3] - r[1]);
    if (t === "counter" || t === "island") rect(r, WET);
    else if (t === "fridge") rect(r, ROOM);
    else if (t === "sink") rect(r, "none", 5);
    else if (t === "range") {
      rect(r, ROOM);
      for (const fx of [0.3, 0.7]) for (const fy of [0.3, 0.7]) {
        const [a, b] = P(r[0] + wdt * fx, r[1] + hgt * fy);
        o.push(`<circle cx="${f1(a)}" cy="${f1(b)}" r="${f1(Math.min(wdt, hgt) * 0.15 * s)}" fill="none" stroke="${INK}" stroke-width="2"/>`);
      }
    } else if (t === "tub" || t === "shower") {
      rect(r, ROOM, 8);
      if (t === "tub") { const pad = Math.min(wdt, hgt) * 0.14; rect([r[0] + pad, r[1] + pad, r[2] - pad, r[3] - pad], "none", 14, 2); }
      else { line(r[0], r[1], r[2], r[3], INK, 1.5); line(r[0], r[3], r[2], r[1], INK, 1.5); }
    } else if (t === "toilet") {
      if (wall === "n" || wall === "s") {
        const ty = wall === "n" ? r[1] : r[3] - hgt * 0.28;
        rect([r[0], ty, r[2], ty + hgt * 0.28], ROOM, 0, 2);
        const by = wall === "n" ? r[1] + hgt * 0.62 : r[1] + hgt * 0.38;
        const [a, b] = P(cx, by);
        o.push(`<ellipse cx="${f1(a)}" cy="${f1(b)}" rx="${f1(wdt * 0.38 * s)}" ry="${f1(hgt * 0.34 * s)}" fill="${ROOM}" stroke="${INK}" stroke-width="2"/>`);
      } else {
        const tx = wall === "w" ? r[0] : r[2] - wdt * 0.28;
        rect([tx, r[1], tx + wdt * 0.28, r[3]], ROOM, 0, 2);
        const bx = wall === "w" ? r[0] + wdt * 0.62 : r[0] + wdt * 0.38;
        const [a, b] = P(bx, cy);
        o.push(`<ellipse cx="${f1(a)}" cy="${f1(b)}" rx="${f1(wdt * 0.34 * s)}" ry="${f1(hgt * 0.38 * s)}" fill="${ROOM}" stroke="${INK}" stroke-width="2"/>`);
      }
    } else if (t === "vanity") {
      rect(r, ROOM);
      const [a, b] = P(cx, cy);
      o.push(`<ellipse cx="${f1(a)}" cy="${f1(b)}" rx="${f1(Math.min(wdt, hgt * 1.6) * 0.3 * s)}" ry="${f1(Math.min(hgt, wdt * 1.6) * 0.28 * s)}" fill="none" stroke="${INK}" stroke-width="2"/>`);
    } else if (t === "wh") {
      const [a, b] = P(cx, cy);
      o.push(`<circle cx="${f1(a)}" cy="${f1(b)}" r="${f1(Math.min(wdt, hgt) * 0.45 * s)}" fill="${ROOM}" stroke="${INK}" stroke-width="3"/>`);
    } else if (t === "wd") {
      rect(r, ROOM);
      for (const k of [0, 1]) {
        let c, rr;
        if (wdt >= hgt) { c = [r[0] + wdt * (0.25 + 0.5 * k), cy]; rr = Math.min(wdt / 2, hgt) * 0.3; }
        else { c = [cx, r[1] + hgt * (0.25 + 0.5 * k)]; rr = Math.min(wdt, hgt / 2) * 0.3; }
        const [a, b] = P(c[0], c[1]);
        o.push(`<circle cx="${f1(a)}" cy="${f1(b)}" r="${f1(rr * s)}" fill="none" stroke="${INK}" stroke-width="2"/>`);
      }
    } else if (t === "rod") line(r[0], r[1], r[2], r[3], INK, 2, "3 4");
  }

  const gap = (wall, at, a, b, col) => { const g = seg(wall, at, a, b); line(g[0], g[1], g[2], g[3], col, 12); };
  for (const w of spec.windows || []) {
    gap(w.wall, w.at, w.from, w.to, ROOM);
    for (const off of [-4, 0, 4]) {
      const [xa, ya, xb, yb] = seg(w.wall, w.at, w.from, w.to);
      let [a, b] = P(xa, ya), [c, d] = P(xb, yb);
      if (w.wall === "h") { b += off; d += off; } else { a += off; c += off; }
      o.push(`<line x1="${f1(a)}" y1="${f1(b)}" x2="${f1(c)}" y2="${f1(d)}" stroke="${INK}" stroke-width="1.6"/>`);
    }
  }
  for (const sl of spec.sliders || []) {
    gap(sl.wall, sl.at, sl.from, sl.to, ROOM);
    const a_ = sl.from, b_ = sl.to, mid = (a_ + b_) / 2, ov = (b_ - a_) * 0.07, dd = 0.25;
    for (const [p, q, off] of [[a_, mid + ov, -dd], [mid - ov, b_, dd]]) { const g = seg(sl.wall, sl.at + off, p, q); line(g[0], g[1], g[2], g[3], INK, 3.5); }
  }
  for (const bf of spec.bifolds || []) {
    gap(bf.wall, bf.at, bf.from, bf.to, bgc[bf.bg || "wet"] || WET);
    const [xa, ya, xb, yb] = seg(bf.wall, bf.at, bf.from, bf.to);
    const [a, b] = P(xa, ya), [c, d] = P(xb, yb); const k = (bf.side == null ? 1 : bf.side) * Math.abs(bf.to - bf.from) * 0.25 * s;
    if (bf.wall === "v") o.push(`<polyline points="${f1(a)},${f1(b)} ${f1(a + k)},${f1((b + d) / 2)} ${f1(c)},${f1(d)}" fill="none" stroke="${INK}" stroke-width="2"/>`);
    else o.push(`<polyline points="${f1(a)},${f1(b)} ${f1((a + c) / 2)},${f1(b + k)} ${f1(c)},${f1(d)}" fill="none" stroke="${INK}" stroke-width="2"/>`);
  }
  const door = (hx, hy, L, wall, sw_, hand, col) => {
    const d_ = hand === "right" ? -1 : 1;
    let a, b, ex, ey, sweep, start;
    if (wall === "h") {
      gap("h", hy, Math.min(hx, hx + d_ * L), Math.max(hx, hx + d_ * L), col);
      [a, b] = P(hx, hy); const [c] = P(hx + d_ * L, hy); [ex, ey] = P(hx, hy + sw_ * L); sweep = sw_ * d_ > 0 ? 1 : 0; start = [c, b];
    } else {
      gap("v", hx, Math.min(hy, hy + d_ * L), Math.max(hy, hy + d_ * L), col);
      [a, b] = P(hx, hy); const d = P(hx, hy + d_ * L)[1]; [ex, ey] = P(hx + sw_ * L, hy); sweep = sw_ * d_ > 0 ? 0 : 1; start = [a, d];
    }
    o.push(`<line x1="${f1(a)}" y1="${f1(b)}" x2="${f1(ex)}" y2="${f1(ey)}" stroke="${INK}" stroke-width="3"/>`);
    o.push(`<path d="M${f1(start[0])},${f1(start[1])} A${f1(L * s)},${f1(L * s)} 0 0 ${sweep} ${f1(ex)},${f1(ey)}" fill="none" stroke="${INK}" stroke-width="2" stroke-dasharray="6 5"/>`);
  };
  for (const dr of spec.doors || []) {
    door(dr.hinge[0], dr.hinge[1], dr.len, dr.wall, dr.swing == null ? 1 : dr.swing, dr.hand || "left", bgc[dr.bg || "room"] || ROOM);
  }
  for (const dd of spec.double_doors || []) {
    const a_ = Math.min(dd.from, dd.to), b_ = Math.max(dd.from, dd.to), half = (b_ - a_) / 2, sw_ = dd.swing == null ? 1 : dd.swing, col = bgc[dd.bg || "room"] || ROOM;
    if (dd.wall === "h") { door(a_, dd.at, half, "h", sw_, "left", col); door(b_, dd.at, half, "h", sw_, "right", col); }
    else { door(dd.at, a_, half, "v", sw_, "left", col); door(dd.at, b_, half, "v", sw_, "right", col); }
  }
  for (const op of spec.openings_a || []) {
    const [x1a, y1a, x2a, y2a] = op.line; const L_ = Math.hypot(x2a - x1a, y2a - y1a), ux = (x2a - x1a) / L_, uy = (y2a - y1a) / L_, nx = -uy, ny = ux;
    const [a, b] = P(x1a, y1a), [c, d] = P(x2a, y2a);
    o.push(`<line x1="${f1(a)}" y1="${f1(b)}" x2="${f1(c)}" y2="${f1(d)}" stroke="${ROOM}" stroke-width="12"/>`);
    if (op.type === "window") {
      for (const off of [-4, 0, 4]) o.push(`<line x1="${f1(a + nx * off)}" y1="${f1(b + ny * off)}" x2="${f1(c + nx * off)}" y2="${f1(d + ny * off)}" stroke="${INK}" stroke-width="1.6"/>`);
    } else {
      const mid = L_ / 2, ov = L_ * 0.07;
      for (const [p_, q_, off] of [[0, mid + ov, -3], [mid - ov, L_, 3]]) {
        const [sa, sb] = P(x1a + ux * p_, y1a + uy * p_), [ea, eb] = P(x1a + ux * q_, y1a + uy * q_);
        o.push(`<line x1="${f1(sa + nx * off)}" y1="${f1(sb + ny * off)}" x2="${f1(ea + nx * off)}" y2="${f1(eb + ny * off)}" stroke="${INK}" stroke-width="3.5"/>`);
      }
    }
  }
  for (const fu of spec.furniture || []) {
    const pts = fu.poly ? fu.poly : [[fu.rect[0], fu.rect[1]], [fu.rect[2], fu.rect[1]], [fu.rect[2], fu.rect[3]], [fu.rect[0], fu.rect[3]]];
    const dd = pts.map(([x, y]) => { const [a, b] = P(x, y); return f1(a) + "," + f1(b); }).join(" ");
    o.push(`<polygon points="${dd}" fill="${PINK}" fill-opacity="0.55" stroke="${INK}" stroke-width="1.8" stroke-dasharray="7 5" stroke-linejoin="round"/>`);
    for (const ln of fu.lines || []) {
      const [a, b] = P(ln[0], ln[1]), [c, e] = P(ln[2], ln[3]);
      o.push(`<line x1="${f1(a)}" y1="${f1(b)}" x2="${f1(c)}" y2="${f1(e)}" stroke="${INK}" stroke-width="1.4" stroke-dasharray="5 4"/>`);
    }
    for (const pr of fu.pillows || []) {
      const [a, b] = P(pr[0], pr[1]), [c, e] = P(pr[2], pr[3]);
      o.push(`<rect x="${f1(Math.min(a, c))}" y="${f1(Math.min(b, e))}" width="${f1(Math.abs(c - a))}" height="${f1(Math.abs(e - b))}" rx="5" fill="${ROOM}" fill-opacity="0.7" stroke="${INK}" stroke-width="1.4"/>`);
    }
    if (fu.at) {
      const [px, py] = P(fu.at[0], fu.at[1]);
      o.push(`<text x="${f1(px)}" y="${f1(py)}" font-family="Manrope" font-weight="700" font-size="15" letter-spacing="1.5" fill="${INK}" text-anchor="middle">${esc(fu.label || "")}</text>`);
      if (fu.dims) o.push(`<text x="${f1(px)}" y="${f1(py + 19)}" font-family="Manrope" font-weight="500" font-size="15" fill="${INK}" text-anchor="middle">${esc(fu.dims)}</text>`);
    }
  }
  const cap = spec.caption || ((spec.furniture || []).length ? "Dashed furniture drawn to scale (standard sizes) to show what fits" : "");
  if (cap) o.push(`<text x="540" y="944" font-family="Manrope" font-weight="500" font-size="17" fill="${MUTED}" text-anchor="middle">${esc(cap)}</text>`);
  const en = spec.entry;
  if (en) {
    const [x, y] = P(en.at[0], en.at[1]); const dr = en.dir || "n";
    const v = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] }[dr];
    const bx = x - v[0] * 34, by = y - v[1] * 34, tx = x - v[0] * 12, ty = y - v[1] * 12, px = -v[1], py = v[0];
    o.push(`<polygon points="${f1(bx + px * 16)},${f1(by + py * 16)} ${f1(bx - px * 16)},${f1(by - py * 16)} ${f1(tx)},${f1(ty)}" fill="${INK}"/>`);
    const lx = x - v[0] * ((dr === "n" || dr === "s") ? 54 : 92), ly = y - v[1] * 54;
    o.push(`<rect x="${f1(lx - 52)}" y="${f1(ly - 15)}" width="104" height="30" rx="15" fill="${PINK}"/>`);
    o.push(`<text x="${f1(lx + 1)}" y="${f1(ly + 6.5)}" font-family="Manrope" font-weight="800" font-size="18" letter-spacing="2" fill="${INK}" text-anchor="middle">ENTRY</text>`);
  }
  for (const [x, y, t, size] of spec.labels || []) {
    const [px, py] = P(x, y); const lines = String(t).split("\n");
    lines.forEach((ln, i) => {
      const yy = py + size * 0.35 + (i - (lines.length - 1) / 2) * size * 1.2;
      o.push(`<text x="${f1(px)}" y="${f1(yy)}" font-family="Manrope" font-weight="700" font-size="${size}" letter-spacing="${f1(size * 0.03)}" fill="${INK}" text-anchor="middle">${esc(ln.toUpperCase())}</text>`);
    });
  }
  for (const [x, y, tx] of spec.sizes || []) {
    const [px, py] = P(x, y);
    o.push(`<text x="${f1(px)}" y="${f1(py + 6)}" font-family="Manrope" font-weight="500" font-size="17" fill="${MUTED}" text-anchor="middle">${esc(tx)}</text>`);
  }
  const lx_ = P(x0, 0)[0], rx_ = P(x1, 0)[0];
  for (const n of notes) {
    const side = n.side || "right"; const lines = n.text.split("\n");
    const tx = side === "left" ? lx_ - 22 : rx_ + 26; const anchor = side === "left" ? "end" : "start";
    const ty = P(0, n.y != null ? n.y : n.to[1])[1];
    lines.forEach((ln, i) => o.push(`<text x="${f1(tx)}" y="${f1(ty + i * 32)}" font-family="Manrope" font-weight="700" font-size="25" letter-spacing="-0.5" fill="${INK}" text-anchor="${anchor}">${esc(ln)}</text>`));
    const [ex, ey] = P(n.to[0], n.to[1]); const sx = tx + (side === "left" ? 9 : -9), sy = ty + (lines.length - 1) * 16 - 8;
    o.push(`<line x1="${f1(sx)}" y1="${f1(sy)}" x2="${f1(ex)}" y2="${f1(ey)}" stroke="${INK}" stroke-width="2.5" stroke-linecap="round"/>`);
    o.push(`<circle cx="${f1(ex)}" cy="${f1(ey)}" r="7" fill="${PINK}" stroke="${INK}" stroke-width="2.5"/>`);
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
<rect width="${W}" height="${H}" fill="${BG}"/>
<rect x="0" y="0" width="${W}" height="14" fill="${PINK}"/>
<text x="87" y="118" font-family="Manrope" font-weight="700" font-size="70" letter-spacing="-2" word-spacing="4" fill="${INK}">${esc(spec.title)}</text>
<text x="90" y="178" font-family="Manrope" font-weight="500" font-size="34" letter-spacing="-0.5" fill="${MUTED}">${esc(spec.sub)}</text>
${o.join("")}
<rect x="0" y="960" width="${W}" height="120" fill="${PINK}"/>
<text x="90" y="1029" font-family="Manrope" font-weight="500" font-size="24" fill="${INK}">Layout for illustration; approximate</text>
<g transform="translate(788.55 1022) scale(0.044)"><path fill="${INK}" d="${LOGO}"/><path fill="${INK}" fill-rule="evenodd" d="${DOT}"/></g>
<text x="988" y="1051" font-family="Manrope" font-weight="600" font-size="15" fill="${INK}" text-anchor="end">Nashville Apartment Locators</text>
</svg>`;
}
const [, , specPath, outPath] = process.argv;
const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
fs.writeFileSync(outPath, renderSvg(spec), "utf8");
console.log(outPath);
