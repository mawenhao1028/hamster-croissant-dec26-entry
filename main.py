#!/usr/bin/env python3
import os, struct, zlib, sys

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = r; buf[i+1] = g; buf[i+2] = b

def fill_rect(x0, y0, x1, y1, r, g, b):
    x0 = max(0, int(x0)); y0 = max(0, int(y0))
    x1 = min(W, int(x1)); y1 = min(H, int(y1))
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        seg = bytearray((x1-x0)*3)
        for i in range(0, len(seg), 3):
            seg[i]=r; seg[i+1]=g; seg[i+2]=b
        buf[base:base+len(seg)] = seg

def fill_ellipse(cx, cy, rx, ry, r, g, b):
    if rx <= 0 or ry <= 0: return
    x0 = max(0, int(cx-rx-1)); x1 = min(W, int(cx+rx+2))
    y0 = max(0, int(cy-ry-1)); y1 = min(H, int(cy+ry+2))
    for y in range(y0, y1):
        dy = (y+0.5 - cy) / ry
        if abs(dy) > 1: continue
        hw = rx * (1.0 - dy*dy) ** 0.5
        xl = int(cx - hw); xr = int(cx + hw) + 1
        xl = max(0, xl); xr = min(W, xr)
        if xr <= xl: continue
        base = (y*W + xl)*3
        seg = bytearray((xr-xl)*3)
        for i in range(0, len(seg), 3):
            seg[i]=r; seg[i+1]=g; seg[i+2]=b
        buf[base:base+len(seg)] = seg

def fill_poly(pts, r, g, b):
    ys = [p[1] for p in pts]
    ymin = max(0, int(min(ys)))
    ymax = min(H-1, int(max(ys))+1)
    n = len(pts)
    for y in range(ymin, ymax+1):
        scan = []
        j = n-1
        for i in range(n):
            yi = pts[i][1]; yj = pts[j][1]
            xi = pts[i][0]; xj = pts[j][0]
            if (yi > y) != (yj > y):
                xint = (xj - xi) * (y - yi) / (yj - yi) + xi
                scan.append(xint)
            j = i
        scan.sort()
        for k in range(0, len(scan)-1, 2):
            x0 = int(scan[k]); x1 = int(scan[k+1]) + 1
            x0 = max(0, x0); x1 = min(W, x1)
            if x1 <= x0: continue
            base = (y*W + x0)*3
            seg = bytearray((x1-x0)*3)
            for i in range(0, len(seg), 3):
                seg[i]=r; seg[i+1]=g; seg[i+2]=b
            buf[base:base+len(seg)] = seg

def thick_line(x0, y0, x1, y1, thick, r, g, b):
    dx = x1-x0; dy = y1-y0
    steps = max(1, int((dx*dx+dy*dy)**0.5))
    for s in range(steps+1):
        t = s/steps
        cx = x0 + dx*t; cy = y0 + dy*t
        fill_ellipse(cx, cy, thick/2, thick/2, r, g, b)

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(buf[y*W*3:(y+1)*W*3])
    def chunk(typ, data):
        return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ+data) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))

def main():
    try:
        os.makedirs("/output", exist_ok=True)
    except Exception:
        pass
    # warm wall
    fill_rect(0, 0, W, H, 236, 216, 186)
    # counter
    fill_rect(0, 740, W, H, 165, 115, 78)
    fill_rect(0, 720, W, 745, 195, 145, 95)
    # window
    fill_rect(60, 50, 430, 420, 250, 235, 198)
    fill_rect(80, 70, 410, 400, 244, 224, 178)
    fill_rect(235, 50, 255, 420, 115, 85, 58)
    fill_rect(60, 225, 430, 245, 115, 85, 58)
    # croissant giant, centered-right
    cx, cy = 640, 560
    fill_ellipse(cx, cy, 300, 175, 205, 145, 55)
    fill_ellipse(cx-110, cy, 230, 150, 228, 172, 78)
    fill_ellipse(cx-130, cy, 75, 50, 236, 216, 186)  # hole
    fill_ellipse(cx+120, cy-40, 100, 45, 238, 188, 88)
    fill_ellipse(cx-180, cy+55, 90, 40, 185, 125, 48)
    # crumbs trailing behind (left)
    for (a,b) in [(330,700),(360,720),(300,735),(390,745),(345,760),(280,715)]:
        fill_ellipse(a, b, 7, 4, 198, 148, 58)
    # harness/scarf around croissant
    thick_line(cx-260, cy-120, cx-230, cy+120, 16, 190, 55, 55)
    thick_line(cx+240, cy-120, cx+210, cy+120, 16, 190, 55, 55)
    thick_line(cx-260, cy-120, cx+240, cy-120, 16, 190, 55, 55)
    # rope to hamster
    thick_line(cx-250, cy+30, 300, 680, 7, 115, 75, 45)
    # hamster (tiny, left) - bigger relative than before
    hx, hy = 260, 690
    fill_ellipse(hx, hy, 58, 46, 198, 138, 68)
    fill_ellipse(hx-2, hy-38, 42, 36, 208, 148, 78)
    # puffed cheeks
    fill_ellipse(hx-34, hy-28, 20, 18, 228, 168, 108)
    fill_ellipse(hx+30, hy-28, 20, 18, 228, 168, 108)
    # ears
    fill_ellipse(hx-28, hy-66, 13, 15, 198, 118, 58)
    fill_ellipse(hx+24, hy-66, 13, 15, 198, 118, 58)
    # eyes (squinting with effort)
    fill_ellipse(hx-13, hy-42, 6, 4, 38, 28, 18)
    fill_ellipse(hx+11, hy-42, 6, 4, 38, 28, 18)
    # brows
    thick_line(hx-20, hy-50, hx-6, hy-46, 3, 60, 40, 25)
    thick_line(hx+4, hy-46, hx+18, hy-50, 3, 60, 40, 25)
    # nose
    fill_ellipse(hx-1, hy-28, 5, 4, 58, 38, 28)
    # mouth strain (open)
    fill_ellipse(hx-1, hy-18, 8, 6, 80, 40, 30)
    # arms straining pulling rope
    thick_line(hx+26, hy-8, hx+70, hy-20, 10, 198, 138, 68)
    thick_line(hx+26, hy+6, hx+70, hy+18, 10, 198, 138, 68)
    # legs braced
    thick_line(hx-22, hy+34, hx-42, hy+58, 10, 198, 138, 68)
    thick_line(hx+14, hy+34, hx+34, hy+58, 10, 198, 138, 68)
    # tail
    thick_line(hx-48, hy+6, hx-68, hy-8, 6, 198, 138, 68)
    # sweat drops (effort)
    fill_ellipse(hx+40, hy-48, 5, 8, 120, 170, 210)
    fill_ellipse(hx-46, hy-44, 4, 7, 120, 170, 210)
    # jam jar
    fill_rect(900, 540, 990, 700, 175, 55, 55)
    fill_ellipse(945, 540, 45, 14, 195, 75, 75)
    fill_ellipse(945, 700, 45, 14, 145, 45, 45)
    # mug
    fill_rect(90, 600, 175, 705, 195, 195, 205)
    fill_ellipse(132, 600, 42, 12, 215, 215, 225)
    fill_ellipse(132, 705, 42, 12, 165, 165, 175)
    thick_line(175, 640, 210, 640, 12, 195, 195, 205)
    thick_line(210, 620, 210, 660, 12, 195, 195, 205)

    out = "/output/entry.png"
    try:
        write_png(out)
    except Exception:
        try:
            os.makedirs("/output", exist_ok=True)
            write_png(out)
        except Exception:
            pass
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        try:
            os.makedirs("/output", exist_ok=True)
        except Exception:
            pass
        sys.exit(0)
