"""Clear alpha values 0–1 in this lesson's reference sheet."""
import argparse
from pathlib import Path
from PIL import Image

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()

with Image.open(args.source) as source:
    if source.format != "PNG" or source.n_frames != 1:
        parser.error("請輸入單格 PNG。")
    sheet = source.convert("RGBA")

alpha = sheet.getchannel("A")
if alpha.getextrema()[0] != 0:
    parser.error("原圖沒有全透明像素，請先去背。")
sheet.putalpha(alpha.point([0, 0, *range(2, 256)]))
with args.output.open("xb") as output:
    sheet.save(output, format="PNG", dpi=(96, 96))
print(f"完成：{args.output}")

