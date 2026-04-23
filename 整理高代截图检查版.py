from __future__ import annotations

import csv
import shutil
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "高代作业整理"
OUTPUT_DIR = ROOT / "高代作业检查版"
CSV_PATH = OUTPUT_DIR / "检查清单.csv"
README_PATH = OUTPUT_DIR / "README.md"

# Excel 中记录的题号顺序。
WEEKS: dict[str, list[str]] = {
    "第一周": ["2.1", "2.5", "2.2(1)", "2.2(3)", "2.3", "2.7", "2.8(1)", "2.24"],
    "第二周": [
        "2.9(1)",
        "2.9(2)",
        "2.12",
        "2.18",
        "2.19",
        "2.13(2)",
        "2.13(3)",
        "2.25",
        "2.28",
        "2.32(1)",
        "2.32(3)",
        "2.32(4)",
        "2.32(6)",
        "2.33",
        "2.37",
    ],
    "第三周": [
        "2.34",
        "2.39",
        "2.42",
        "2.44",
        "2.48_第一个矩阵",
        "2.53_A",
        "2.55",
        "2.56",
        "2.60",
        "2.51",
        "2.52",
        "2.47",
        "2.62",
        "2.64",
    ],
    "第四周": ["3.1", "3.5", "3.7", "3.9", "2.66", "2.73", "3.6", "3.31", "3.11", "3.25(1)", "3.25(2)", "3.26", "3.28"],
    "第五周": ["3.38", "3.10", "3.27(1)", "3.27(3)", "3.30", "3.36(1)", "3.36(2)", "3.32", "3.33", "3.39", "1.8"],
    "第六周": ["3.8", "3.12", "3.17", "3.40"],
    "第七周": ["3.13", "3.14", "3.21", "3.37", "3.34", "3.35", "3.48(1)(2)", "3.51"],
}


def display_name(stem: str) -> str:
    return stem.replace("_第一个矩阵", "（第一个矩阵）").replace("_A", "（A）")


def review_flag(width: int) -> str:
    if width < 500:
        return "重点检查"
    if width < 900:
        return "建议检查"
    return ""


def main() -> None:
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows: list[list[str | int]] = []

    for week, items in WEEKS.items():
        week_source = SOURCE_DIR / week
        week_output = OUTPUT_DIR / week
        week_output.mkdir(parents=True, exist_ok=True)
        pdf_images: list[Image.Image] = []

        for idx, stem in enumerate(items, start=1):
            source_path = week_source / f"{stem}.png"
            if not source_path.exists():
                raise FileNotFoundError(f"缺少截图: {source_path}")

            target_name = f"{idx:02d}_{display_name(stem)}.png"
            target_path = week_output / target_name
            shutil.copy2(source_path, target_path)

            with Image.open(source_path) as image:
                width, height = image.size
                pdf_images.append(image.convert("RGB"))

            rows.append(
                [
                    week,
                    idx,
                    display_name(stem),
                    width,
                    height,
                    review_flag(width),
                    str(source_path.relative_to(ROOT)),
                    str(target_path.relative_to(ROOT)),
                ]
            )

        first_image, *rest_images = pdf_images
        (OUTPUT_DIR / f"{week}_检查版.pdf").parent.mkdir(parents=True, exist_ok=True)
        first_image.save(
            OUTPUT_DIR / f"{week}_检查版.pdf",
            save_all=True,
            append_images=rest_images,
            resolution=150,
        )
        for image in pdf_images:
            image.close()

    with CSV_PATH.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["周次", "顺序", "题号", "宽度", "高度", "检查提示", "原图", "检查版文件"])
        writer.writerows(rows)

    lines = [
        "# 高代作业检查版",
        "",
        "原始截图已按 Excel 中的题号顺序复制到各周文件夹。",
        "你可以优先检查 `检查清单.csv` 里标记为“重点检查”或“建议检查”的题。",
        "",
        "## 周次顺序",
    ]
    for week, items in WEEKS.items():
        lines.append(f"- {week}: {', '.join(display_name(item) for item in items)}")

    README_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
