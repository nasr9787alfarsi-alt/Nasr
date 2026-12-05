"""Assemble the PDO_Character_Production approval package from the V3 working folder.
Usage: python3 package_v3.py WORK_DIR PACKAGE_ROOT
WORK_DIR holds final/*.blend, exp/ (glb, fbx, export reports), pres/ (renders), sheets/, rigdef/, tex/, ref_*."""
import sys, os, shutil, glob
from PIL import Image, ImageDraw, ImageFont

WK, ROOT = (os.path.abspath(a) for a in sys.argv[1:3])
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def cp(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def jpg(src, dst, q=90):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.open(src).convert("RGB").save(dst, quality=q, optimize=True)


for kind in ("Teacher", "Engineer"):
    w = kind[0]; K = f"{ROOT}/{kind}"
    cp(f"{WK}/final/{kind}_Final.blend", f"{K}/{kind}_Final.blend")
    for ext in ("glb", "fbx"):
        cp(f"{WK}/exp/{kind}_Final.{ext}", f"{K}/{kind}_Final.{ext}")
    cp(f"{WK}/exp/{kind}_export_report.json", f"{K}/Rig_Documentation/{kind}_export_report.json")
    # textures: the supplied branding art (unmodified crops) used by the decals; all other materials are procedural
    os.makedirs(f"{K}/Textures", exist_ok=True)
    if kind == "Engineer":
        for f in ("Oman_Flag_supplied.png", "PDO_Emblem_supplied.png", "PDO_Emblem_supplied_x7.png"):
            cp(f"{WK}/tex/{f}", f"{K}/Textures/{f}")
    open(f"{K}/Textures/README.txt", "w").write(
        "All textures are packed inside the .blend. Skin, cloth, hair, leather, metal and glass are procedural\n"
        "Cycles materials (no image maps)." + ("\nThe image files here are the supplied PDO emblem and Oman flag art,\n"
                                               "cropped from the files you sent (no redrawing or recolouring); the x7 file is a\n"
                                               "Lanczos enlargement of the 140 px emblem crop used on the helmet." if kind == "Engineer" else "") + "\n")
    # references: the approved character sheet + supplied photos
    cp(f"{WK}/ref_sheet.png", f"{K}/References/Approved_Character_Sheet.png")
    if kind == "Engineer":
        for f, n in (("ref_uniform.jpg", "Supplied_Uniform_Photo.jpg"), ("ref_flag.jpg", "Supplied_Oman_Flag.jpg"),
                     ("ref_emblem.jpg", "Supplied_PDO_Emblem.jpg"), ("ref_logo.jpg", "Supplied_PDO_Full_Logo.jpg")):
            cp(f"{WK}/{f}", f"{K}/References/{n}")
    # renders (individual stills as JPG to keep the repository small) + labelled sheets (PNG)
    for f in sorted(glob.glob(f"{WK}/pres/{w}_*.png")):
        jpg(f, f"{K}/Renders/{os.path.basename(f)[:-4]}.jpg")
    for f in sorted(glob.glob(f"{WK}/sheets/{w}_*.png")):
        cp(f, f"{K}/Renders/sheets/{os.path.basename(f)}")
    # deformation tests
    fs = sorted(glob.glob(f"{WK}/rigdef/{kind}_*.png"))
    for f in fs:
        jpg(f, f"{K}/Rig_Documentation/deformation/{os.path.basename(f)[:-4]}.jpg")
    if fs:
        cw, ch = 520, 669; cols = 4; rows = (len(fs) + cols - 1) // cols
        S = Image.new("RGB", (cols * cw, rows * (ch + 40) + 70), (238, 238, 236)); d = ImageDraw.Draw(S)
        d.text((12, 16), f"{kind.upper()} - deformation stress tests (rendered from the rig)", font=ImageFont.truetype(FB, 30), fill=(30, 30, 30))
        for i, f in enumerate(fs):
            r, c = divmod(i, cols)
            im = Image.open(f).convert("RGB").resize((cw - 10, ch - 10))
            S.paste(im, (c * cw + 5, 70 + r * (ch + 40)))
            lab = os.path.basename(f)[len(kind) + 1:-4].replace("_", " ")
            d.text((c * cw + 10, 70 + r * (ch + 40) + ch - 4), lab, font=ImageFont.truetype(FR, 22), fill=(30, 30, 30))
        S.save(f"{K}/Rig_Documentation/{kind}_deformation_tests.png", optimize=True)
    cp(os.path.join(os.path.dirname(os.path.abspath(__file__)), "RIG_V3_GUIDE.md"), f"{K}/Rig_Documentation/RIG_GUIDE.md")

# combined
C = f"{ROOT}/Combined"
for f in glob.glob(f"{WK}/sheets/C_*.png"):
    cp(f, f"{C}/sheets/{os.path.basename(f)}")
for f in ("both_front", "both_q", "silhouette_front", "silhouette_q", "silhouette_side"):
    if os.path.exists(f"{WK}/pres/{f}.png"):
        jpg(f"{WK}/pres/{f}.png", f"{C}/Renders/{f}.jpg")
# Combined_Presentation.png: side-by-side over silhouettes
a = Image.open(f"{WK}/sheets/C_1_Side_by_Side.png").convert("RGB"); b = Image.open(f"{WK}/sheets/C_2_Silhouettes.png").convert("RGB")
b = b.resize((a.width, round(b.height * a.width / b.width)))
S = Image.new("RGB", (a.width, a.height + b.height), (238, 238, 236)); S.paste(a, (0, 0)); S.paste(b, (0, a.height))
S.save(f"{C}/Combined_Presentation.png", optimize=True)

# branding comparison: supplied art next to the rendered decal
E = f"{ROOT}/Engineer"
pairs = [("Supplied PDO emblem", f"{WK}/tex/PDO_Emblem_supplied.png", "Rendered: helmet", f"{WK}/pres/E_brand_helmet.png"),
         ("Supplied PDO emblem", f"{WK}/tex/PDO_Emblem_supplied.png", "Rendered: chest", f"{WK}/pres/E_brand_chest.png"),
         ("Supplied Oman flag", f"{WK}/tex/Oman_Flag_supplied.png", "Rendered: outer right sleeve", f"{WK}/pres/E_brand_flag.png")]
tw = 420
S = Image.new("RGB", (2 * tw + 60, len(pairs) * (tw + 50) + 20), (238, 238, 236)); d = ImageDraw.Draw(S)
for i, (la, fa, lb, fb) in enumerate(pairs):
    y = 20 + i * (tw + 50)
    for j, (lab, f) in enumerate(((la, fa), (lb, fb))):
        im = Image.open(f).convert("RGB"); im.thumbnail((tw, tw), Image.LANCZOS)
        x = 20 + j * (tw + 20)
        S.paste(im, (x + (tw - im.width) // 2, y + (tw - im.height) // 2))
        d.text((x, y + tw + 8), lab, font=ImageFont.truetype(FR, 20), fill=(30, 30, 30))
S.save(f"{E}/References/branding_comparison.png", optimize=True)
print("packaged", ROOT)
