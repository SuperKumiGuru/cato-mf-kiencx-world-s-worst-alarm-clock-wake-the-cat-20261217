#!/usr/bin/env python3
# Caption-free painting of a frantic red alarm clock shaking itself apart trying to wake an impossibly deep-sleeping orange cat.
import os, struct, zlib, math

W = H = 1024

def cc(v):
    # clamp float to 0..255 integer (color value)  
    v = max(-256.0, min(256.0, v))
    return max(0, min(255, int(round(v))))

def cp(v):
    # clamp int coord to 0..H-1
    return max(0, min(H - 1, v))

def tc(r, g, b):
    return (cc(r), cc(g), cc(b))

# Color buffer for blL (Bresenham thick line)  
_cv = bytearray([0, 0, 0])

def sc(r, g, b):
    _cv[:] = [max(0, min(255, int(round(c)))) for c in (r, g, b)]

def fbE(rows, cx, cy, rx, ry, C):
    """Filled ellipse / circle into canvas rows. C is (cr,cg,cb) tuple."""
    cr, cg, cb = C
    for dy in range(-ry, ry + 1):
        yy = cy + dy
        if yy < 0 or yy >= H:
            continue
        half_w = max(1, int(rx * math.sqrt(max(0.0001, 1.0 - (dy * dy) / (ry * ry)))))
        x_lo = max(0, cx - half_w)
        x_hi = min(W - 1, cx + half_w)
        row = rows[yy]
        for xx in range(x_lo, x_hi + 1):
            i3 = xx * 3
            row[i3]   = cr
            row[i3+1] = cg
            row[i3+2] = cb

def fbC(rows, cx, cy, r, C):
    """Filled circle (shortcut)."""
    fbE(rows, cx, cy, r, r, C)

def blL(rows, x0, y0, x1, y1, sw=4):
    """Bresenham thick line using global _cv colour."""
    dx = abs(x1 - x0)
    dy_ = abs(y1 - y0)
    sx = 1 if (x1 > x0) else -1
    sy = 1 if (y1 > y0) else -1
    e__ = dx - dy_
    cx2, cy2 = x0, y0
    cr, cg, cb = _cv[0], _cv[1], _cv[2]
    while True:
        for oy in range(-sw, sw + 1):
            row_y = max(0, min(H - 1, cy2 + oy))
            r_ow = rows[row_y]
            x_lo = max(0, cx2 - sw)
            x_hi = min(W - 1, cx2 + sw)
            for px in range(x_lo, x_hi + 1):
                i3 = px * 3
                r_ow[i3]   = cr
                r_ow[i3+1] = cg
                r_ow[i3+2] = cb
        if cx2 == x1 and cy2 == y1:
            break
        e2 = 2 * e__
        if e2 > -dy_:
            e__ -= dy_
            cx2 += sx
        if e2 < dx:
            e__ += dx
            cy2 += sy

# ── colour lookup dicts (cat / clock) ───────────────────────────────
CB = dict(b=(240,130,40), bl=(255,210,160), p=(255,190,175),
          s=(200,95,25), e=(8,28,12), n=(255,140,140),
          m=(55,28,14), w=(210,175,115), z=(200,200,225))
CK = dict(r=(240,50,50), gl=(210,190,105), sh=(255,240,175),
       clp=(70,60,42), rl=(240,200,130), f=(250,248,238),
       bd=(65,65,85), we=(255,255,250), pu=(15,10,5),
       ct=(255,255,255), bw=(70,38,26), md=(45,18,12),
       mm=(30,12,6), ml=(18,5,4), hm=(35,35,55), hs=(235,45,35),
       tb=(30,30,50), st=(255,230,80), swt=(90,170,240),
       crk=(255,255,180))

def draw_bg(rows):
    """Radial gradient background."""
    hw = W // 2; hh = H // 2
    for y in range(H):
        row_ = rows[y]
        br = max(0, 248 - y)
        bg = min(255, int(235 + y * 0.4))
        bb = min(255, int(210 + y * 0.8))
        yc2 = ((y - hh) / hw) ** 2
        for x in range(W):
            xc_f = (x - hw) / hw
            dist = math.sqrt(xc_f * xc_f + yc2)
            fac = max(0, 1.0 - dist * 0.15)
            i3 = x * 3
            row_[i3]   = cc(br * fac)
            row_[i3+1] = max(0, min(255, int(bg * fac)))
            vb = int(bb * fac)
            row_[i3+2] = 255 if vb >= 256 else vb

# ── drawing functions ───────────────────────────────────────────────
def draw_cat(rows, cat_cx, cat_cy):
    ox = cat_cx; oyb = cat_cy + 80     # body center (behind cat)
    fbE(rows, ox, oyb, 130, 60, CB['b']) # orange body
    fbE(rows, ox, oyb+8, 55, 28, CB['bl'])# lighter belly

    # Tail curling up in the air
    for i in range(60):
        ti = i / 59.0 if (i < 59) else 1.0
        ang = math.radians(-30 + 200 * ti)
        tx_ = ox - 75 + int(60 * math.cos(ang))
        ty_ = oyb - 65 - int(60 * math.sin(ang))
        rsz = 9 if (i < 30) else (5 if (i < 48) else 3)
        fbC(rows, max(0,min(W-1, tx_)), cp(ty_), max(1,rsz), CB['b'])

    # Head
    hcx = ox + 90; hcy = oyb - 60
    fbC(rows, hcx, hcy, 48, (245,135,45))   # orange head base

    # Ears (triangular shapes built from filled circles)
    sc(245,135,45)        # ear color matches head
    # Left ear
    fbC(rows, max(0,hcx-35), cp(hcy-48), 10, (245,135,45))
    blL(rows, max(0,hcx-35), cp(hcy-48), max(0,hcx-10), cp(hcy-46), sw=9)
    sc(*CB['p'])          # pink inner ear
    blL(rows, max(0,hcx-28), cp(hcy-55), max(0,hcx-18), cp(hcy-67), sw=4)
    # Right ear
    fbC(rows, max(0,hcx+35), cp(hcy-48), 10, (245,135,45))
    blL(rows, max(0,hcx+10), cp(hcy-46), max(0,hcx+35), cp(hcy-48), sw=9)
    blL(rows, max(0,hcx+18), cp(hcy-57), max(0,hcx+26), cp(hcy-52), sw=4)

    # Forehead stripes (dark orange marks on the cat's brow)
    sc(*CB['s'])
    for off in range(3):
        sx_v = hcx - 18 + off * 18
        blL(rows, sx_v, cp(hcy-46), max(0,sx_v+4), cp(hcy-32), sw=3)

    # Sleepy closed eyes (arcs pointing down: ∩ shape)
    sc(*CB['e'])           # dark brown eye color
    for eo in [-18, 18]:
        ey_x = hcx + eo; ey_y = hcy - 4
        for ang_ in range(175, 370):
            rad = math.radians(ang_)
            px_v = max(0,min(W-1, int(ey_x + 9 * math.cos(rad))))
            py_v = cp(int(ey_y + 5 * math.sin(rad)))
            if (py_v >= 0) and (py_v < H):
                rows[py_v][px_v*3:(px_v+1)*3] = CB['e']

    # Nose — small pink oval at center of face
    nose_y = hcy + 14
    fbC(rows, hcx, cp(nose_y), 5, CB['n'])   # rosy nose

    # Mouth — sleepy curve below the nose
    sc(*CB['m'])           # dark brown mouth
    for ang_ in range(150, 220):
        mx_v = max(0,min(W-1, int(hcx + 10 * math.cos(math.radians(ang_)))))
        my_v = cp(int(nose_y + 5 * math.sin(math.radians(ang_))))
        rows[my_v][mx_v*3:(mx_v+1)*3] = CB['m']

    # Whiskers — thin strokes radiating from snout
    sc(*CB['w'])           # pale whisker color
    for wi in range(4):
        wy_ = hcy - 2 + wi * 5
        blL(rows, max(0,hcx+38), cp(wy_), max(0,hcx+90+wi*6), cp(wy_+(wi-2)*2), sw=2)

    # Paws — kicking up!
    sc(240,125,38)        # paw base
    fbE(rows, ox-70, oyb+72, 22, 16, (240,125,38))  # left paw on clock face
    fbE(rows, ox+110, oyb+48, 22, 14, (240,125,38)) # right paw up in air
    sc(*CB['p'])          # pink paw pads
    for ddx in [-7, 0, 7]:
        px_v = max(0,min(W-1, ox-70+ddx)); py_v = cp(oyb+82)
        fbC(rows, px_v, py_v, 4, CB['p'])
    for ddx in [-7, 0, 7]:
        px_v = max(0,min(W-1, ox+105+ddx)); py_v = cp(oyb+60)
        fbC(rows, px_v, py_v, 4, CB['p'])

    # Snoring bubbles — deep sleep (no text — purely visual)
    sc(*CK['swt'])         # translucent blue-white for snore puffs
    for bx_, by_, br in [(hcx+40,hcy-88,7),(hcx+62,hcy-105,5),(hcx+78,hcy-118,3)]:
        fbC(rows, max(0,min(W-1,bx_)), cp(max(0,by_)), br, CK['swt'])


def draw_alrm(rows, clock_cx, clock_cy):
    """Alarm clock right in the cat's face — bells ringing, hands flailing."""
    cxm = clock_cx; cyf = clock_cy + 18          # clock face center
    fr = 62            # face radius; brd_ = outer body radius
    brd_ = 85

    # Shadow beneath the clock
    fbE(rows, cxm+18, clock_cy+80, 72, 16, (45,45,55))

    # Legs — two normal ones, one kicking up in panic!
    sc(100,92,80)      # dark grey metal legs
    blL(rows, max(0,cxm-55), cp(clock_cy+38), cxm-55, cp(clock_cy+72), sw=6)
    fbC(rows, cxm-55, cp(clock_cy+75), 12, (82,68,58))  # left foot knob
    blL(rows, max(0,cxm+55), cp(clock_cy+38), cxm+55, cp(clock_cy+72), sw=6)
    fbC(rows, cxm+55, cp(clock_cy+75), 12, (82,68,58))  # right foot knob
    sc(100,92,80)      # kicking leg — straight up-right!
    blL(rows, cxm+30, cp(clock_cy+36), min(W-1,cxm+105), cp(max(0,clock_cy-18)), sw=7)
    fbC(rows, max(0,min(W-1,cxm+105)), max(0,cp(clock_cy-20)), 14, (90,78,55))

    # Left alarm bell (on the clock's body)
    for bx_ in [cxm-65]:
        by_ = clock_cy - 88
        fbC(rows, max(0,bx_), cp(by_), 32, CK['gl'])   # gold bell base
        fbC(rows, max(0,bx_), cp(by_), 21, (220,200,115))  # inner bell highlight
        sc(*CK['sh']); blL(rows, max(0,bx_-6), cp(by_-8), min(W-1,bx_+6), cp(by_+12), sw=8)

    # Right alarm bell
    for bx_ in [cxm+65]:
        by_ = clock_cy - 88
        fbC(rows, max(0,min(W-1,bx_)), cp(by_), 32, CK['gl'])
        fbC(rows, max(0,min(W-1,bx_)), cp(by_), 21, (220,200,115))

    # Clock body — large red circle with golden rim
    fbC(rows, cxm, clock_cy, brd_, CK['r'])       # main red body  
    for rrng in range(brd_+22, max(0,brd_-8), -1):
        rrng_ = max(3, rrng)
        ratio_ = (brd_ + 22 - rrng_) / 22.0
        ri_c = tc(CK['rl'][0]*ratio_, CK['rl'][1]*ratio_, CK['rl'][2]*ratio_)
        fbE(rows, cxm, clock_cy, rrng_, rrng_, ri_c)

    # Clock face — white/light grey circle in the center
    fbC(rows, cxm, cyf, fr, CK['f'])

    # Outer border ring on the face
    sc(*CK['bd'])
    for ang_ in range(361):
        rad = math.radians(ang_)
        fx_i = int(cxm + (fr - 2) * math.cos(rad))
        fy_i = int(cyf + (fr - 2) * math.sin(rad))
        if (0 <= fx_i < W) and (0 <= fy_i < H):
            rows[fy_i][fx_i*3:(fx_i+1)*3] = CK['bd']

    # Eyes — wide open terror!
    el_x = cxm - 22; ey_y = cyf - 8   # left eye center
    er_x = cxm + 22; eq_y = cyf - 6  # right eye center
    fbC(rows, el_x, ey_y, 18, CK['we'])      # white sclera
    fbC(rows, er_x, eq_y, 18, CK['we'])
    sc(*CK['pu']); fbC(rows, max(0,min(W-1,el_x+4)), cp(max(0,ey_y-2)), 5, CK['pu'])
    sc(*CK['pu']); fbC(rows, max(0,min(W-1,er_x+3)), cp(eq_y), 6, CK['pu'])

    # Eye catchlights (white dots in pupils — makes the eyes look alive)
    sc(*CK['ct']); rows[max(0,cp(ey_y-7))][(max(0,min(W-1,el_x+2)))*3:(max(0,min(W-1,el_x+2))+1)*3] = CK['ct']
    sc(*CK['ct']); rows[max(0,cp(eq_y-8))][(max(0,min(W-1,er_x+4)))*3:(max(0,min(W-1,er_x+4))+1)*3] = CK['ct']

    # Eyebrows — raised high in alarm!
    sc(*CK['bw'])
    blL(rows, max(0,el_x-28), cp(max(0,ey_y-36)), min(W-1,el_x+28), cp(max(0,ey_y-48)), sw=5)
    blL(rows, max(0,er_x-28), cp(max(0,eq_y-36)), min(W-1,er_x+28), cp(max(0,eq_y-48)), sw=5)

    # Mouth — gaping scream (wide open with rounded edge = semi-circle of color)
    smx_lo = int(cxm - 30); smx_hi = int(cxm + 30)
    for sy_m in range(max(0,int(cyf+10)), min(H, int(cyf+58))):
        dy_f = (sy_m - (cyf+24)) / 28.0   # normalized vertical position (-1 to 1)
        if abs(dy_f) >= 1.0: continue
        rw_ = max(2, int(30 * math.sqrt(max(0.001, 1 - dy_f*dy_f))))
        mx_l = max(smx_lo, cxm - rw_)
        mx_h = min(smx_hi, cxm + rw_)
        for sx_m in range(mx_l, mx_h + 1):
            de_ = abs(sx_m - cxm) / max(1, rw_)
            if de_ > 0.75: color_ = CK['md']
            elif de_ > 0.50: color_ = CK['mm']
            else: color_ = CK['ml']
            rows[sy_m][sx_m*3:(sx_m+1)*3] = color_

    # Vibration / shake lines: clock shaking itself apart trying to wake the cat!
    sc(55,55,70)         # shadow-grey motion lines  
    vx_list = [(cxm-28,clock_cy-42,cxm-48,clock_cy-67),  # top-left wave
               (cxm+28,clock_cy-38,cxm+55,clock_cy-58),   # top-right
               (cxm-38,clock_cy+15,cxm-60,clock_cy+2),    # left  
               (cxm+22,clock_cy+25,cxm+45,clock_cy+38)]   # lower-right
    for sl_ in vx_list: blL(rows, sl_[0], cp(sl_[1]), max(0,min(W-1,sl_[2])), cp(max(0,sl_[3])), sw=3)

    # Tiny stress cracks radiating from the clock body (straining beyond limits!)
    sc(*CK['crk'])       # bright cream crack highlights
    for ca in [45, 135, 225, 315]:
        c_start_r = brd_ + 10
        for cd in range(3):
            cr = int(c_start_r + cd * 8)
            ccx = cxm + int(cr * math.cos(math.radians(ca)))
            ccy = clock_cy + int(cr * math.sin(math.radians(ca)))
            fbC(rows, max(0,min(W-1,ccx)), cp(max(0,max(0,ccy))), max(2,3-cd), CK['crk'])

    # Clock hands — frozen at a comical time
    sc(*CK['hm'])   # hour hand — short & thick, pointing near 4 o'clock
    ha_ = math.radians(4.2 * (math.pi / 12))   # ~4:10-ish position
    hl_x_ = cxm + int(35 * math.cos(ha_))
    hl_y_ = cyf + int(35 * math.sin(ha_))
    blL(rows, cxm, cp(cyf), max(0,min(W-1,hl_x_)), cp(max(0,hl_y_)), sw=5)

    sc(*CK['hs'])   # second hand — long & red, spinning wildly!
    sa_ = math.radians(62 * (math.pi / 12))
    sl_x_ = cxm + int(52 * math.cos(sa_))
    sl_y_ = cyf + int(52 * math.sin(sa_))
    blL(rows, cxm, cp(cyf), max(0,min(W-1,sl_x_)), cp(max(0,sl_y_)), sw=2)

    # Minute hand — medium blue-grey, pointing left (past hour mark)
    sc(40, 38, 55)
    ma_ = math.radians(-50 * (math.pi / 12))
    ml_x_ = cxm + int(48 * math.cos(ma_))
    ml_y_ = cyf + int(48 * math.sin(ma_))
    blL(rows, cxm, cp(cyf), max(0,min(W-1,ml_x_)), cp(max(0,ml_y_)), sw=3)

    # Center pin — small black circle at hand intersection
    sc(*CK['tb']); fbC(rows, cxm, cp(cyf), 4, CK['tb'])

    # Hour tick marks around the face rim (thick ticks for 12/3/6/9, thin for others)
    sc(*CK['tb'])
    for hm_ in range(12):
        ang = math.radians(hm_ * 30 - 90)
        rad_a = math.radians(ang) if False else math.radians(hm_ * 30 - 90)
        thick = (hm_ % 3 == 0)    # every third hour gets a thicker mark
        out_x = int(cxm + (fr - 2) * math.cos(rad_a))
        out_y = int(cyf + (fr - 2) * math.sin(rad_a))
        ins_r = 16 if thick else 8
        in_x = int(cxm + (fr - 2 - ins_r) * math.cos(rad_a))
        in_y = int(cyf + (fr - 2 - ins_r) * math.sin(rad_a))
        blL(rows, max(0,min(W-1,in_x)), cp(max(0,in_y)),
            max(0,min(W-1,out_x)), cp(max(0,out_y)), sw=(3 if thick else 2))

    # Shock stars around the clock!
    sc(*CK['st'])
    for stx in [cxm - 95, cxm + 108, cxm + 85]:
        for sty in [clock_cy - 95, clock_cy - 88, clock_cy - 140]:
            sx_ = max(0,min(W-1, stx)); sy_ = cp(max(0, sty))
            fbC(rows, sx_, sy_, 5, CK['st'])
            for da_ in [0,45,90,135,180,225,270,315]:
                dx_s = int(round(7 * math.cos(math.radians(da_))))
                dy_s = int(round(7 * math.sin(math.radians(da_))))
                rows[cp(max(0,sy_+dy_s))][(max(0,min(W-1,sx_+dx_s)))*3:(max(0,min(W-1,sx_+dx_s))+1)*3] = CK['st']

    # Sweat drops near the bells (from all the alarm ringing!)
    sc(*CK['swt'])
    for sx_d in [cxm - 78, cxm + 55]:
        sy_d = clock_cy - 25
        rows[cp(max(0,sy_d-6))][(max(0,min(W-1,sx_d)))*3:(max(0,min(W-1,sx_d))+1)*3] = CK['swt']
        fbC(rows, max(0,min(W-1,sx_d)), cp(sy_d), 5, CK['swt'])

# ── PNG creation helpers ───────────────────────────────────────────
def make_png(raw_rgb):
    """Build bytes for a valid 8-bit RGB PNG at WxH."""
    def _chunk(ct, dat):
        crct = struct.pack(">I", zlib.crc32((ct + dat)) & 0xFFFFFFFF)
        return struct.pack(">I", len(dat)) + ct + dat + crct
    hdr = b"\x89PNG\r\n\x1a\n"
    ihdr_d = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    idat_c = zlib.compress(raw_rgb, 5)
    return hdr + _chunk(b"IHDR", ihdr_d) + _chunk(b"IDAT", idat_c) + _chunk(b"IEND", b"")

def main():
    """Build canvas and paint the scene, write /output/entry.png."""
    rows = [bytearray(W * 3) for _ in range(H)]

    center_x = W // 2        # horizontal center of our scene
    cat_cy   = H // 2 + 40   # cat sits slightly below mid-screen
    clock_cy = cat_cy - 85   # clock is above / near the cat's face

    draw_bg(rows)
    draw_cat(rows, center_x, cat_cy)
    draw_alrm(rows, center_x, clock_cy)

    raw_rgb = b""
    for row_ in rows:
        raw_rgb += b"\x00" + bytes(row_)  # PNG filter byte per row (type=0: None)

    os.makedirs("/output", exist_ok=True)
    png_data = make_png(raw_rgb)
    with open("/output/entry.png", "wb") as fh:
        fh.write(png_data)


if __name__ == "__main__":
    main()
