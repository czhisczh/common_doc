from __future__ import annotations

from pathlib import Path

import fitz
from PIL import Image


ROOT = Path(__file__).resolve().parent
PDF_PATH = ROOT / "高等代数B教材2026.pdf"
OUTPUT_DIR = ROOT / "高代作业精裁" / "第一周"
MERGED_PDF = ROOT / "高代作业精裁" / "第一周_仅包含版.pdf"
MANIFEST = ROOT / "高代作业精裁" / "第一周_裁切说明.md"
LEGACY_DIR = ROOT / "高代作业整理" / "第一周"

# 统一保留整页正文宽度，只裁高度。
X0 = 18
X1 = 575
ZOOM = 2.4
TARGET_WIDTH = int(round((X1 - X0) * ZOOM))

# page 为 0-based 页号；top/bottom 为 PDF 坐标。
# bottom 统一取到下一题起点之前，避免把下一题开头带进来。
CROPS = [
    {"order": 1, "name": "2.1", "page": 35, "top": 154, "bottom": 586},
    {"order": 2, "name": "2.5", "page": 36, "top": 466, "bottom": 676},
    {
        "order": 3,
        "name": "2.2(1)",
        "legacy_source": "2.2(1).png",
        "legacy_trim_top": 16,
        "legacy_trim_bottom": 20,
    },
    {"order": 4, "name": "2.2(3)", "page": 36, "top": 92, "bottom": 139},
    {"order": 5, "name": "2.3", "page": 36, "top": 136, "bottom": 231},
    {"order": 6, "name": "2.7", "page": 53, "top": 513, "bottom": 583},
    {"order": 7, "name": "2.8(1)", "page": 53, "top": 584, "bottom": 671},
    {"order": 8, "name": "2.24", "page": 55, "top": 313, "bottom": 402},
]


def render_crop(pdf: fitz.Document, page_index: int, top: float, bottom: float, output: Path) -> None:
    page = pdf.load_page(page_index)
    clip = fitz.Rect(X0, top, X1, bottom)
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip, alpha=False)
    pix.save(output)


def normalize_legacy(source_name: str, trim_top: int, trim_bottom: int, output: Path) -> None:
    source = LEGACY_DIR / source_name
    with Image.open(source) as image:
        cropped = image.crop((0, trim_top, image.width, image.height - trim_bottom))
        canvas = Image.new("RGB", (TARGET_WIDTH, cropped.height), "white")
        canvas.paste(cropped, (0, 0))
        canvas.save(output)


def merge_pdf(image_paths: list[Path], output_pdf: Path) -> None:
    images = [Image.open(path).convert("RGB") for path in image_paths]
    first, *rest = images
    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    first.save(output_pdf, save_all=True, append_images=rest, resolution=150)
    for image in images:
        image.close()


def write_manifest() -> None:
    lines = [
        "# 第一周裁切说明",
        "",
        "本版直接从教材 PDF 重截，策略为：",
        "- 横向统一保留正文页宽，不再单独裁窄宽度。",
        "- 纵向只保留本题，从本题起点裁到下一题起点之前。",
        "- `2.2(1)`、`2.2(3)`、`2.8(1)` 仅保留对应子题。",
        "",
        "## 输出顺序",
    ]
    for item in CROPS:
        if "page" in item:
            source_desc = f"教材第 {item['page'] + 1} 页"
        else:
            source_desc = f"旧截图 {item['legacy_source']}（去掉上边残留并补齐统一宽度）"
        lines.append(f"- {item['order']:02d} {item['name']}：{source_desc}")
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf = fitz.open(PDF_PATH)
    outputs: list[Path] = []

    for item in CROPS:
        output = OUTPUT_DIR / f"{item['order']:02d}_{item['name']}.png"
        if "legacy_source" in item:
            normalize_legacy(
                item["legacy_source"],
                item["legacy_trim_top"],
                item.get("legacy_trim_bottom", 0),
                output,
            )
        else:
            render_crop(pdf, item["page"], item["top"], item["bottom"], output)
        outputs.append(output)

    merge_pdf(outputs, MERGED_PDF)
    write_manifest()


if __name__ == "__main__":
    main()
