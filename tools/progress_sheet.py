"""Contact sheet of the recovered progress images, in time order (run with the project .venv: needs Pillow)."""
import glob, os
from PIL import Image, ImageDraw
D = "/home/hex/Clew/results/figures/progress"
fs = sorted(f for f in glob.glob(os.path.join(D, "[0-9][0-9][0-9]_*")) if f.endswith((".png", ".jpg")))
W, H, cols = 300, 200, 10; rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * (H + 18)), "white"); d = ImageDraw.Draw(sheet)
for k, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); im.thumbnail((W - 6, H - 6))
    x, y = (k % cols) * W, (k // cols) * (H + 18)
    sheet.paste(im, (x + 3, y + 3)); d.text((x + 4, y + H + 2), os.path.basename(f)[:44], fill="black")
sheet.save(os.path.join(D, "contact_sheet.png")); print(len(fs), "images on", os.path.join(D, "contact_sheet.png"))
