"""Build a LINE sticker ZIP from transparent PNG artwork using Pillow."""

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageOps


COUNTS = {"static": {8, 16, 24, 32, 40}, "animated": {8, 16, 24}}
BODY_SIZE = {"static": (370, 320), "animated": (320, 270)}
MAIN_SIZE = (240, 240)
TAB_SIZE = (96, 74)


def png_files(folder):
    """Numeric names such as 01.png, 02.png preserve intended order."""
    if not folder.is_dir():
        raise ValueError(f"找不到來源資料夾：{folder}")
    return sorted(
        (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".png"),
        key=lambda path: path.name.lower(),
    )


def read_png(path):
    with Image.open(path) as image:
        if image.format != "PNG" or getattr(image, "is_animated", False):
            raise ValueError(f"來源應是單格 PNG：{path}")
        return image.convert("RGBA")


def artwork_bounds(image):
    alpha = image.getchannel("A")
    minimum, maximum = alpha.getextrema()
    if maximum == 0 or minimum > 0:
        raise ValueError("素材須含可見圖案與完全透明的背景。")
    return alpha.getbbox()


def split_grid(image, rows, cols):
    width, height = image.size
    if rows > height or cols > width:
        raise ValueError("網格行列數超出圖片尺寸。")
    return [
        image.crop((c * width // cols, r * height // rows,
                    (c + 1) * width // cols, (r + 1) * height // rows))
        for r in range(rows)
        for c in range(cols)
    ]


def resize_and_pad(image, box, target, margin):
    inner = (target[0] - 2 * margin, target[1] - 2 * margin)
    art = ImageOps.contain(image.crop(box), inner, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", target, (0, 0, 0, 0))
    x, y = (target[0] - art.width) // 2, (target[1] - art.height) // 2
    canvas.paste(art, (x, y))  # Copy RGBA directly, including the original alpha.
    return canvas


def png_bytes(frames, duration_ms=0, loops=1):
    output = BytesIO()
    options = {"format": "PNG", "optimize": True, "dpi": (96, 96)}
    if len(frames) > 1:
        step, extra = divmod(duration_ms, len(frames))
        options.update(
            save_all=True, append_images=frames[1:],
            duration=[step + (i < extra) for i in range(len(frames))],
            loop=loops, disposal=0, blend=0,
        )
    frames[0].save(output, **options)
    return output.getvalue()


def frame_group(folder):
    paths = png_files(folder)
    if not 5 <= len(paths) <= 20:
        raise ValueError(f"{folder.name}：每張動態貼圖需 5–20 格 PNG。")
    frames = [read_png(path) for path in paths]
    if any(frame.size != frames[0].size for frame in frames):
        raise ValueError(f"{folder.name}：同張貼圖各影格必須使用相同畫布。")
    bounds = [artwork_bounds(frame) for frame in frames]
    union = (
        min(box[0] for box in bounds), min(box[1] for box in bounds),
        max(box[2] for box in bounds), max(box[3] for box in bounds),
    )
    return frames, union


def check_output(name, payload, size, frame_count, duration_ms, loops, limit):
    if len(payload) > limit:
        raise ValueError(f"{name} 有 {len(payload):,} bytes，超過 {limit:,} bytes；請精簡素材。")
    with Image.open(BytesIO(payload)) as image:
        if image.format != "PNG" or image.mode != "RGBA" or image.size != size:
            raise ValueError(f"{name} 的色彩模式、格式或尺寸有誤。")
        if image.n_frames != frame_count:
            raise ValueError(f"{name} 的相鄰影格可能重複並被合併；請調整動作。")
        if frame_count > 1:
            if image.info.get("loop") != loops:
                raise ValueError(f"{name} 的循環次數不符。")
            timeline = []
            for i in range(frame_count):
                image.seek(i)
                timeline.append(image.info.get("duration", 0))
                artwork_bounds(image)
            if sum(timeline) != duration_ms:
                raise ValueError(f"{name} 的總影格時長不符。")
        else:
            artwork_bounds(image)


def build_pack(kind, source, grid, cover, duration_ms, loops, limit):
    if kind == "static":
        if grid:
            items = split_grid(read_png(source), *grid)
        else:
            items = [read_png(path) for path in png_files(source)]
    else:
        if not source.is_dir():
            raise ValueError(f"找不到動態來源資料夾：{source}")
        items = sorted(p for p in source.iterdir() if p.is_dir())
    if len(items) not in COUNTS[kind]:
        raise ValueError(f"{kind} 目前有 {len(items)} 張；允許張數：{sorted(COUNTS[kind])}。")
    if not 1 <= cover <= len(items):
        raise ValueError("封面序號超出貼圖張數。")

    result = {}

    def add(name, frames, box, size, margin):
        rendered = [resize_and_pad(frame, box, size, margin) for frame in frames]
        payload = png_bytes(rendered, duration_ms, loops)
        check_output(name, payload, size, len(frames), duration_ms, loops, limit)
        result[name] = payload

    for i, item in enumerate(items, 1):
        if kind == "animated":
            frames, box = frame_group(item)
        else:
            frames, box = [item], artwork_bounds(item)
        add(f"{i:02}.png", frames, box, BODY_SIZE[kind], 10)
        if i == cover:
            add("main.png", frames, box, MAIN_SIZE, 10)
            add("tab.png", frames[:1], box, TAB_SIZE, 4)

    archive = BytesIO()
    with ZipFile(archive, "w", ZIP_DEFLATED) as zip_file:
        for name, data in result.items():
            zip_file.writestr(name, data)
    if archive.tell() > 60_000_000:
        raise ValueError("ZIP 超出本工具採用的 60 MB 上限。")
    return archive.getvalue(), result


def parse_grid(text):
    try:
        rows, cols = (int(x) for x in text.lower().split("x"))
        if rows < 1 or cols < 1:
            raise ValueError
    except ValueError as error:
        raise argparse.ArgumentTypeError("請以行x列輸入，例如 2x4。") from error
    return rows, cols


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=COUNTS)
    parser.add_argument("source", type=Path)
    parser.add_argument("--grid", type=parse_grid, help="靜態整張拼圖的行x列")
    parser.add_argument("--cover", type=int, default=1)
    parser.add_argument("--seconds", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--loops", type=int, choices=range(1, 5), default=2)
    parser.add_argument("--limit-kb", type=int, choices=(300, 1000), default=1000)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.kind == "animated" and (args.grid or args.seconds * args.loops > 4):
        parser.error("動態模式使用分組影格資料夾，秒數 × 循環不得超過 4。")
    if args.out.suffix.lower() != ".zip":
        parser.error("輸出檔名須以 .zip 結尾。")

    try:
        if args.out.exists():
            raise ValueError(f"輸出已存在，請使用新檔名：{args.out}")
        archive, files = build_pack(
            args.kind, args.source, args.grid, args.cover,
            args.seconds * 1000, args.loops, args.limit_kb * 1000,
        )
        with args.out.open("xb") as output:
            output.write(archive)
    except (OSError, ValueError, SyntaxError) as error:
        parser.exit(1, f"停止打包：{error}\n")

    for name, data in sorted(files.items()):
        print(f"{name:8} {len(data):>8,} bytes")
    print(f"完成：{args.out}（{len(files)} 個 PNG 檔）")


if __name__ == "__main__":
    main()
