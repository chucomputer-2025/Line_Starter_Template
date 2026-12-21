"""Validate a static LINE sticker ZIP with the lesson's defaults."""
import argparse
import sys
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from PIL import Image


def inspect(path, count, class_rules):
    if path.stat().st_size >= 60_000_000:
        raise ValueError("ZIP 須小於 60 MB。")
    names = [f"{i:02}.png" for i in range(1, count + 1)] + ["main.png", "tab.png"]
    fixed = {"main.png": (240, 240), "tab.png": (96, 74)}
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted(names):
            raise ValueError("ZIP 根目錄的名稱或張數不符，或含重複及額外檔案。")
        for name in names:
            size = archive.getinfo(name).file_size
            if size >= 1_000_000:
                raise ValueError(f"{name} 須小於 1 MB（課堂採 1,000,000 bytes）。")
            with Image.open(BytesIO(archive.read(name))) as image:
                if image.format != "PNG" or image.n_frames != 1:
                    raise ValueError(f"{name} 須為靜態 PNG。")
                width, height = image.size
                target = fixed.get(name)
                if target is None and class_rules:
                    target = (370, 320)
                if target and image.size != target:
                    raise ValueError(f"{name} 應為 {target[0]}×{target[1]} px。")
                if not target and (width > 370 or height > 320 or width % 2 or height % 2):
                    raise ValueError(f"{name} 寬高須為偶數且不超過 370×320 px。")
                dpi = image.info.get("dpi", (0, 0))
                # 72 dpi becomes about 72.009 after PNG pixels/meter rounding.
                if min(dpi) < 72:
                    raise ValueError(f"{name} 的 DPI 低於 72 或沒有 DPI 資訊。")
                if image.mode != "RGBA":
                    raise ValueError(f"{name} 請輸出為 RGBA。")
                alpha = image.getchannel("A")
                bbox = alpha.getbbox()
                if not bbox or alpha.getextrema()[0] != 0:
                    raise ValueError(f"{name} 請保留可見圖案與透明背景。")
                left, top, right, bottom = bbox
                margin = min(left, top, width - right, height - bottom)
                if class_rules and margin < (4 if name == "tab.png" else 10):
                    raise ValueError(f"{name} 透明邊界不足，本檔只有 {margin} px。")
                print(f"{name:8} {width:3}×{height:<3} {size:>8,} bytes"
                      f"  最小透明邊界 {margin:>2} px")
    print(f"通過本機檢查：{len(names)} 個 PNG，ZIP {path.stat().st_size:,} bytes。")
    print("請再目視檢查構圖、文字、透明殘邊與商品資訊。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    parser.add_argument("--count", type=int, choices=(8, 16, 24, 32, 40), default=8)
    parser.add_argument("--flexible-size", action="store_true", help="接受官方正文尺寸範圍，略過課堂的固定尺寸與留白門檻")
    args = parser.parse_args()
    try:
        inspect(args.zip_path, args.count, not args.flexible_size)
    except (OSError, ValueError, BadZipFile) as error:
        print(f"檢查失敗：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

