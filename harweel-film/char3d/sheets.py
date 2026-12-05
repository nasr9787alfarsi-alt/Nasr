"""Assemble Phase-1 presentation sheets from present.py renders.

Usage: python3 sheets.py RENDER_DIR OUT_DIR
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

R, O = sys.argv[1:3]
os.makedirs(O, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter"
F = lambda s, w="SemiBold": ImageFont.truetype(f"{FD}/Inter-{w}.otf", s)
BG, INK, SUB = (236, 238, 241), (28, 32, 38), (92, 100, 112)
NAMES = {"T": "THE TEACHER", "E": "THE ENGINEER"}


def tile(path, w, h):
    im = Image.open(path).convert("RGB")
    im.thumbnail((w, h), Image.LANCZOS)
    c = Image.new("RGB", (w, h), (226, 228, 232)); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return c


def sheet(fname, title, sub, rows, cell_w, cell_h, pad=24, label_h=44):
    cols = max(len(r) for r in rows)
    W = pad + cols * (cell_w + pad)
    H = 150 + len(rows) * (cell_h + label_h + pad) + 40
    S = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(S)
    d.text((pad, 34), title, font=F(46, "Bold"), fill=INK)
    d.text((pad, 96), sub, font=F(22, "Regular"), fill=SUB)
    y = 150
    for row in rows:
        x = pad
        for path, label in row:
            if os.path.exists(f"{R}/{path}.png"):
                S.paste(tile(f"{R}/{path}.png", cell_w, cell_h), (x, y))
            d.text((x, y + cell_h + 10), label, font=F(22), fill=INK)
            x += cell_w + pad
        y += cell_h + label_h + pad
    d.text((pad, H - 36), "Supplied final models, rigged. Faces, proportions and colours unchanged. "
           "Emblem decals cut from the official logo file.", font=F(18, "Regular"), fill=SUB)
    S.save(f"{O}/{fname}.jpg", quality=92)
    print("sheet", fname, S.size)


for w in ("T", "E"):
    n = NAMES[w]
    sheet(f"{w}_1_turnaround", f"{n} — TURNAROUND", "Relaxed A-pose on the rig: front, 3/4, left side, right side, rear",
          [[(f"{w}_front", "Front"), (f"{w}_q", "Three-quarter"), (f"{w}_side", "Left side"), (f"{w}_rside", "Right side"),
            (f"{w}_back", "Rear")]], 600, 800)
    sheet(f"{w}_2_face", f"{n} — FACE & EXPRESSIONS", "Face controls: mouth shape keys, jaw, brows, cheeks, eye look and blink",
          [[(f"{w}_face", "Front close-up"), (f"{w}_face_q", "3/4 close-up"), (f"{w}_blink", "Blink control")],
           [(f"{w}_expr_smile", "Smile"), (f"{w}_expr_happy", "Happy"), (f"{w}_expr_surprised", "Surprised")],
           [(f"{w}_expr_thinking", "Thinking"), (f"{w}_expr_serious", "Serious"), (f"{w}_expr_explaining", "Explaining (talking)")]],
          600, 600)
    sheet(f"{w}_3_lipsync_hands", f"{n} — LIP-SYNC SHAPES & HANDS", "Viseme shapes used by the English lip-sync; hand poses from the finger rig",
          [[(f"{w}_vis_AEI", "AA / EH / IY"), (f"{w}_vis_O", "OH"), (f"{w}_vis_U", "OO / W"), (f"{w}_vis_BMP", "M / B / P")],
           [(f"{w}_hand_open", "Open / explaining"), (f"{w}_hand_point", "Pointing"), (f"{w}_hand_thumbs", "Thumbs up"),
            (f"{w}_hand_fist", "Fist")]], 520, 520)
det_T = [[("T_detail_collar", "Bow tie, collar, lapels"), ("T_detail_jacket", "Jacket front, pockets, buttons"),
          ("T_detail_glasses", "Round glasses")],
         [("T_detail_book", "Book in right hand"), ("T_hand_grip", "Grip pose"), ("T_detail_shoes", "Leather shoes, trouser hems")]]
det_E = [[("E_detail_helmet", "Helmet emblem (official file)"), ("E_detail_chest", "Chest emblem, radio, pockets, zip"),
          ("E_detail_glasses", "Dark sunglasses")],
         [("E_detail_flag", "Oman flag patch (right shoulder)"), ("E_detail_back", "Back: reflective bands"),
          ("E_detail_boots", "Safety boots, leg reflectors")]]
sheet("T_4_details", "THE TEACHER — CLOTHING & ACCESSORIES", "Olive-green suit, white shirt, red bow tie, glasses, book",
      det_T, 600, 600)
sheet("E_4_details", "THE ENGINEER — CLOTHING & ACCESSORIES", "Blue coverall, white helmet, sunglasses, radio, black gloves and boots",
      det_E, 600, 600)
sheet("0_both", "HARWEEL — CHARACTERS", "Teacher and engineer, rigged, at the same scale",
      [[("both_front", "Teacher (left) · Engineer (right)")]], 1600, 900)
