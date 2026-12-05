"""Assemble labelled presentation sheets from present_v3.py renders.  Usage: python3 sheets_v3.py RENDER_DIR OUT_DIR"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BG = (238, 238, 236); INK = (30, 32, 36); SUB = (95, 98, 105)
NAME = {"T": "TEACHER", "E": "ENGINEER"}


def font(p, s):
    return ImageFont.truetype(p, s)


def sheet(fname, title, subtitle, cells, cols, cell_w, note=None):
    """cells: list of (png name, label). All cells are fitted to cell_w wide, keeping aspect."""
    ims = []
    for f, lab in cells:
        p = f"{SRC}/{f}.png"
        if not os.path.exists(p):
            print("missing", p); continue
        im = Image.open(p).convert("RGB")
        im = im.resize((cell_w, round(im.height * cell_w / im.width)), Image.LANCZOS)
        ims.append((im, lab))
    if not ims:
        return
    rows = (len(ims) + cols - 1) // cols
    pad, lab_h, head = 24, 44, 130
    ch = max(i.height for i, _ in ims)
    W = cols * cell_w + (cols + 1) * pad
    H = head + rows * (ch + lab_h + pad) + pad + (40 if note else 0)
    S = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(S)
    d.text((pad, 28), title, font=font(FB, 44), fill=INK)
    d.text((pad, 84), subtitle, font=font(FR, 24), fill=SUB)
    for k, (im, lab) in enumerate(ims):
        r, c = divmod(k, cols)
        x = pad + c * (cell_w + pad); y = head + r * (ch + lab_h + pad)
        S.paste(im, (x, y))
        d.text((x + 4, y + im.height + 8), lab, font=font(FR, 26), fill=INK)
    if note:
        d.text((pad, H - 48), note, font=font(FR, 20), fill=SUB)
    S.save(f"{OUT}/{fname}.png", optimize=True)
    print("sheet", fname, S.size)


CAM = "Cycles, identical studio key/fill/rim lighting and lens for both characters"
for w in "TE":
    n = NAME[w]
    sheet(f"{w}_1_Turnaround", f"{n} - turnaround", f"Front / three-quarter / side / rear.  {CAM}.",
          [(f"{w}_front", "Front"), (f"{w}_q", "Three-quarter"), (f"{w}_side", "Side"), (f"{w}_back", "Rear")], 4, 700)
    sheet(f"{w}_2_Face_Hands", f"{n} - face and hand close-ups", "Neutral face, three-quarter face, relaxed hand.",
          [(f"{w}_face", "Face - front"), (f"{w}_face_q", "Face - three-quarter"), (f"{w}_hand_closeup", "Hand - relaxed")], 3, 760)
    ex = ("neutral", "smile", "wide_smile", "surprise", "confusion", "concern", "thinking", "talking", "blink", "look_side")
    sheet(f"{w}_3_Expressions", f"{n} - expression sheet",
          "Facial shape keys (driven from the Face control) + jaw, eyelid, brow and eye-aim bones. Rendered from the rig, not painted.",
          [(f"{w}_expr_{e}", e.replace("_", " ").capitalize()) for e in ex], 5, 520)
    if w == "E":
        sheet("E_3b_Eyes_Without_Glasses", "ENGINEER - eye rig check (safety glasses hidden for this sheet only)",
              "The dark safety glasses hide the eyes in normal shots. Here they are hidden so the lids, brows and eye aim can be checked.",
              [(f"E_noglasses_{e}", e.replace("_", " ").capitalize()) for e in ("neutral", "surprise", "concern", "blink", "look_side")], 5, 520)
    vis = ("AA", "EE", "OO", "OH", "MBP", "FV", "L", "CH")
    sheet(f"{w}_4_Visemes", f"{n} - English lip-sync mouth shapes", "Visemes: AA (father), EE (see), OO (food), OH (go), M/B/P, F/V, L, CH/SH/J.",
          [(f"{w}_vis_{v}", v) for v in vis], 4, 560)
    hp = ("open", "point", "fist", "thumbs_up", "ok", "grip", "wave")
    sheet(f"{w}_5_Hand_Gestures", f"{n} - hand gesture sheet", "Finger bones (3 per finger + thumb), wrist and forearm twist posed on the rig.",
          [(f"{w}_hand_{h}", h.replace("_", " ").capitalize()) for h in hp], 4, 560)
    if w == "T":
        det = [("T_detail_collar", "Collar, lapels, bow tie"), ("T_detail_jacket", "Jacket: buttons, pockets, folds"),
               ("T_detail_glasses", "Glasses"), ("T_detail_book", "Book (cover, pages, thickness)"), ("T_detail_shoes", "Formal shoes")]
    else:
        det = [("E_detail_helmet", "Helmet, suspension, PDO emblem"), ("E_detail_chest", "Chest: emblem, pockets, snaps"),
               ("E_detail_flag", "Oman flag patch - outer right sleeve"), ("E_detail_flag_q", "Flag visible in 3/4 view"),
               ("E_detail_radio_gloves", "Radio, gloves"), ("E_detail_glasses", "Safety sunglasses"),
               ("E_detail_back", "Back: reflective strips"), ("E_detail_boots", "Safety boots")]
    sheet(f"{w}_6_Clothing_Accessories", f"{n} - clothing and accessory details", "Garments are separate modelled meshes skinned to the rig.",
          det, 4 if w == "E" else 3, 620)
sheet("C_1_Side_by_Side", "Side-by-side comparison", f"Same scale, same camera, same lighting.  {CAM}.",
      [("both_front", "Front"), ("both_q", "Three-quarter")], 2, 1100)
sheet("C_2_Silhouettes", "Black silhouette test", "Flat black, no lighting: the two characters must read as different people by shape alone.",
      [("silhouette_front", "Front"), ("silhouette_q", "Three-quarter"), ("silhouette_side", "Side")], 3, 760)
