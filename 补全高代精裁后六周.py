from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image


ROOT = Path(__file__).resolve().parent
PDF_PATH = ROOT / "高等代数B教材2026.pdf"
OUTPUT_ROOT = ROOT / "高代作业精裁"
LEGACY_ROOT = ROOT / "高代作业整理"

X0 = 18
X1 = 575
ZOOM = 2.4
TARGET_WIDTH = int(round((X1 - X0) * ZOOM))
CONTINUATION_TOP = 60
BOTTOM_PAD = 5
TOP_PAD = 5


@dataclass(frozen=True)
class Position:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float


WEEKS: dict[str, list[dict[str, object]]] = {
    "第二周": [
        {"name": "2.9(1)", "type": "legacy", "source": "第二周/2.9(1).png"},
        {"name": "2.9(2)", "type": "legacy", "source": "第二周/2.9(2).png"},
        {"name": "2.12", "type": "exercise", "exercise": "2.12"},
        {"name": "2.18", "type": "exercise", "exercise": "2.18"},
        {"name": "2.19", "type": "exercise", "exercise": "2.19"},
        {"name": "2.13(2)", "type": "vertical_subpart", "exercise": "2.13", "subpart": 2, "include_title": False},
        {"name": "2.13(3)", "type": "vertical_subpart", "exercise": "2.13", "subpart": 3, "include_title": False},
        {"name": "2.25", "type": "exercise", "exercise": "2.25"},
        {"name": "2.28", "type": "exercise", "exercise": "2.28"},
        {"name": "2.32(1)", "type": "horizontal_subpart", "exercise": "2.32", "start_subpart": 1, "end_subpart": 1},
        {"name": "2.32(3)", "type": "legacy", "source": "第二周/2.32(3).png"},
        {"name": "2.32(4)", "type": "legacy", "source": "第二周/2.32(4).png"},
        {"name": "2.32(6)", "type": "legacy", "source": "第二周/2.32(6).png"},
        {"name": "2.33", "type": "exercise", "exercise": "2.33"},
        {"name": "2.37", "type": "exercise", "exercise": "2.37"},
    ],
    "第三周": [
        {"name": "2.34", "type": "exercise", "exercise": "2.34"},
        {"name": "2.39", "type": "exercise", "exercise": "2.39"},
        {"name": "2.42", "type": "exercise", "exercise": "2.42"},
        {"name": "2.44", "type": "exercise", "exercise": "2.44"},
        {"name": "2.48（第一个矩阵）", "type": "legacy", "source": "第三周/2.48_第一个矩阵.png"},
        {"name": "2.53（A）", "type": "legacy", "source": "第三周/2.53_A.png", "trim_top": 12},
        {"name": "2.55", "type": "exercise", "exercise": "2.55"},
        {"name": "2.56", "type": "exercise", "exercise": "2.56"},
        {"name": "2.60", "type": "exercise", "exercise": "2.60"},
        {"name": "2.51", "type": "exercise", "exercise": "2.51"},
        {"name": "2.52", "type": "exercise", "exercise": "2.52"},
        {"name": "2.47", "type": "exercise", "exercise": "2.47"},
        {"name": "2.62", "type": "exercise", "exercise": "2.62"},
        {"name": "2.64", "type": "exercise", "exercise": "2.64"},
    ],
    "第四周": [
        {"name": "3.1", "type": "exercise", "exercise": "3.1"},
        {"name": "3.5", "type": "exercise", "exercise": "3.5"},
        {"name": "3.7", "type": "exercise", "exercise": "3.7"},
        {"name": "3.9", "type": "exercise", "exercise": "3.9"},
        {"name": "2.66", "type": "exercise", "exercise": "2.66"},
        {"name": "2.73", "type": "exercise", "exercise": "2.73"},
        {"name": "3.6", "type": "exercise", "exercise": "3.6"},
        {"name": "3.31", "type": "exercise", "exercise": "3.31"},
        {"name": "3.11", "type": "exercise", "exercise": "3.11"},
        {"name": "3.25(1)", "type": "legacy", "source": "第四周/3.25(1).png"},
        {"name": "3.25(2)", "type": "legacy", "source": "第四周/3.25(2).png"},
        {"name": "3.26", "type": "exercise", "exercise": "3.26"},
        {"name": "3.28", "type": "exercise", "exercise": "3.28"},
    ],
    "第五周": [
        {"name": "3.38", "type": "exercise", "exercise": "3.38"},
        {"name": "3.10", "type": "exercise", "exercise": "3.10"},
        {"name": "3.27(1)", "type": "legacy", "source": "第五周/3.27(1).png"},
        {"name": "3.27(3)", "type": "legacy", "source": "第五周/3.27(3).png"},
        {"name": "3.30", "type": "exercise", "exercise": "3.30"},
        {"name": "3.36(1)", "type": "legacy", "source": "第五周/3.36(1).png", "trim_right": 110},
        {"name": "3.36(2)", "type": "legacy", "source": "第五周/3.36(2).png", "trim_right": 45},
        {"name": "3.32", "type": "exercise", "exercise": "3.32"},
        {"name": "3.33", "type": "exercise", "exercise": "3.33"},
        {"name": "3.39", "type": "exercise", "exercise": "3.39"},
        {"name": "1.8", "type": "exercise", "exercise": "1.8"},
    ],
    "第六周": [
        {"name": "3.8", "type": "exercise", "exercise": "3.8"},
        {"name": "3.12", "type": "exercise", "exercise": "3.12"},
        {"name": "3.17", "type": "exercise", "exercise": "3.17"},
        {"name": "3.40", "type": "exercise", "exercise": "3.40"},
    ],
    "第七周": [
        {"name": "3.13", "type": "exercise", "exercise": "3.13"},
        {"name": "3.14", "type": "exercise", "exercise": "3.14"},
        {"name": "3.21", "type": "exercise", "exercise": "3.21"},
        {"name": "3.37", "type": "exercise", "exercise": "3.37"},
        {"name": "3.34", "type": "exercise", "exercise": "3.34"},
        {"name": "3.35", "type": "exercise", "exercise": "3.35"},
        {"name": "3.48(1)(2)", "type": "legacy", "source": "第七周/3.48(1)(2).png"},
        {"name": "3.51", "type": "exercise", "exercise": "3.51"},
    ],
}


PDF = fitz.open(PDF_PATH)
TITLE_CACHE: dict[str, Position] = {}
MARKER_CACHE: dict[str, list[tuple[int, Position]]] = {}


def next_exercise_id(exercise: str) -> str:
    chapter, number = exercise.split(".")
    return f"{chapter}.{int(number) + 1}"


def locate_title(exercise: str) -> Position:
    if exercise in TITLE_CACHE:
        return TITLE_CACHE[exercise]

    needle = f"练习{exercise}"
    for page_index in range(PDF.page_count):
        found = PDF.load_page(page_index).search_for(needle)
        if found:
            rect = found[0]
            pos = Position(page_index, rect.x0, rect.y0, rect.x1, rect.y1)
            TITLE_CACHE[exercise] = pos
            return pos
    raise ValueError(f"未找到题目标题: {exercise}")


def markers_for_exercise(exercise: str) -> list[tuple[int, Position]]:
    if exercise in MARKER_CACHE:
        return MARKER_CACHE[exercise]

    start = locate_title(exercise)
    end = locate_title(next_exercise_id(exercise))
    markers: list[tuple[int, Position]] = []
    texts = {"(1)", "(2)", "(3)", "(4)", "(5)", "(6)"}

    for page_index in range(start.page, end.page + 1):
        page = PDF.load_page(page_index)
        page_top = start.y0 if page_index == start.page else CONTINUATION_TOP
        page_bottom = end.y0 if page_index == end.page else page.rect.height - 1

        for x0, y0, x1, y1, text, *_ in page.get_text("words"):
            if text not in texts:
                continue
            if not (page_top <= y0 <= page_bottom):
                continue
            marker_number = int(text[1:-1])
            markers.append((marker_number, Position(page_index, x0, y0, x1, y1)))

    markers.sort(key=lambda item: (item[1].page, item[1].y0, item[1].x0))
    MARKER_CACHE[exercise] = markers
    return markers


def page_content_bottom(page_index: int, min_y: float) -> float:
    page = PDF.load_page(page_index)
    bottoms = [
        y1
        for _, y0, _, y1, text, *_ in page.get_text("words")
        if y0 >= min_y and y0 < 800 and text.strip()
    ]
    if not bottoms:
        return page.rect.height - 55
    return min(page.rect.height - 45, max(bottoms) + BOTTOM_PAD)


def render_clip(page_index: int, x0: float, y0: float, x1: float, y1: float) -> Image.Image:
    page = PDF.load_page(page_index)
    clip = fitz.Rect(x0, y0, x1, y1)
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip, alpha=False)
    buffer = BytesIO(pix.tobytes("png"))
    image = Image.open(buffer).convert("RGB")
    image.load()
    return image


def stack_images(images: list[Image.Image]) -> Image.Image:
    height = sum(image.height for image in images)
    canvas = Image.new("RGB", (TARGET_WIDTH, height), "white")
    current_y = 0
    for image in images:
        canvas.paste(image.convert("RGB"), (0, current_y))
        current_y += image.height
    return canvas


def save_stack(images: list[Image.Image], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    merged = stack_images(images)
    merged.save(output)
    merged.close()
    for image in images:
        image.close()


def build_full_exercise(exercise: str) -> list[Image.Image]:
    start = locate_title(exercise)
    end = locate_title(next_exercise_id(exercise))
    images: list[Image.Image] = []

    for page_index in range(start.page, end.page + 1):
        top = start.y0 - TOP_PAD if page_index == start.page else CONTINUATION_TOP
        if page_index == end.page:
            bottom = end.y0 - TOP_PAD
        else:
            bottom = page_content_bottom(page_index, top)
        images.append(render_clip(page_index, X0, top, X1, bottom))

    return images


def build_vertical_subpart(exercise: str, subpart: int, include_title: bool) -> list[Image.Image]:
    title = locate_title(exercise)
    markers = markers_for_exercise(exercise)
    current_index = next(i for i, item in enumerate(markers) if item[0] == subpart)
    current = markers[current_index][1]
    end = locate_title(next_exercise_id(exercise))

    next_pos = markers[current_index + 1][1] if current_index + 1 < len(markers) else end
    start_page = title.page if include_title else current.page
    start_y = title.y0 - TOP_PAD if include_title else current.y0 - TOP_PAD

    images: list[Image.Image] = []
    for page_index in range(start_page, next_pos.page + 1):
        if page_index == start_page:
            top = start_y
        else:
            top = CONTINUATION_TOP

        if page_index == next_pos.page:
            bottom = next_pos.y0 - TOP_PAD
        else:
            bottom = page_content_bottom(page_index, top)
        images.append(render_clip(page_index, X0, top, X1, bottom))

    return images


def same_row(left: Position, right: Position) -> bool:
    return left.page == right.page and abs(left.y0 - right.y0) < 3


def build_horizontal_subpart(exercise: str, start_subpart: int, end_subpart: int) -> list[Image.Image]:
    title = locate_title(exercise)
    end = locate_title(next_exercise_id(exercise))
    markers = markers_for_exercise(exercise)
    marker_map = {number: pos for number, pos in markers}
    start = marker_map[start_subpart]
    finish = marker_map[end_subpart]

    first_row_y = min(pos.y0 for _, pos in markers)
    title_strip = render_clip(title.page, X0, title.y0 - TOP_PAD, X1, first_row_y - 6)

    row_markers = [pos for _, pos in markers if same_row(start, pos)]
    row_markers.sort(key=lambda pos: pos.x0)
    next_row_markers = [pos for _, pos in markers if pos.page > start.page or pos.y0 > start.y0 + 3]

    next_same_row = next((pos for pos in row_markers if pos.x0 > finish.x0), None)
    next_row = next_row_markers[0] if next_row_markers else None

    x_left = max(X0, start.x0 - 28)
    x_right = next_same_row.x0 - 6 if next_same_row else X1
    y_top = start.y0 - 8
    if next_row is None:
        y_bottom = end.y0 - TOP_PAD
    elif next_row.page != start.page:
        y_bottom = page_content_bottom(start.page, y_top)
    else:
        y_bottom = next_row.y0 - 4

    content = render_clip(start.page, x_left, y_top, x_right, y_bottom)
    padded = Image.new("RGB", (TARGET_WIDTH, content.height), "white")
    padded.paste(content.convert("RGB"), (0, 0))
    content.close()
    return [title_strip, padded]


def build_legacy(source: str, trim_top: int = 0, trim_bottom: int = 0, trim_left: int = 0, trim_right: int = 0) -> list[Image.Image]:
    path = LEGACY_ROOT / source
    with Image.open(path) as image:
        cropped = image.crop((trim_left, trim_top, image.width - trim_right, image.height - trim_bottom))
        canvas = Image.new("RGB", (TARGET_WIDTH, cropped.height), "white")
        canvas.paste(cropped.convert("RGB"), (0, 0))
        return [canvas]


def build_item(item: dict[str, object]) -> list[Image.Image]:
    item_type = item["type"]

    if item_type == "exercise":
        return build_full_exercise(item["exercise"])  # type: ignore[arg-type]
    if item_type == "vertical_subpart":
        return build_vertical_subpart(
            item["exercise"],  # type: ignore[arg-type]
            item["subpart"],  # type: ignore[arg-type]
            item["include_title"],  # type: ignore[arg-type]
        )
    if item_type == "horizontal_subpart":
        return build_horizontal_subpart(
            item["exercise"],  # type: ignore[arg-type]
            item["start_subpart"],  # type: ignore[arg-type]
            item["end_subpart"],  # type: ignore[arg-type]
        )
    if item_type == "legacy":
        return build_legacy(
            item["source"],  # type: ignore[arg-type]
            trim_top=int(item.get("trim_top", 0)),
            trim_bottom=int(item.get("trim_bottom", 0)),
            trim_left=int(item.get("trim_left", 0)),
            trim_right=int(item.get("trim_right", 0)),
        )
    raise ValueError(f"未知类型: {item_type}")


def merge_week_pdf(image_paths: list[Path], output_pdf: Path) -> None:
    images = [Image.open(path).convert("RGB") for path in image_paths]
    first, *rest = images
    first.save(output_pdf, save_all=True, append_images=rest, resolution=150)
    for image in images:
        image.close()


def write_summary() -> None:
    lines = [
        "# 后六周裁切说明",
        "",
        "第二周到第七周按“包含且仅包含”的规则重新生成。",
        "- 整题：直接从教材 PDF 按题目起止位置重截。",
        "- 竖排小题：按小题标号与下一小题/下一题边界重截。",
        "- 横排小题：保留题干，再只截对应小题区域。",
        "- 2.48（第一个矩阵）与 2.53（A）沿用干净旧图，并补齐统一宽度。",
    ]
    (OUTPUT_ROOT / "后六周_裁切说明.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    for week, items in WEEKS.items():
        week_dir = OUTPUT_ROOT / week
        if week_dir.exists():
            for file in week_dir.glob("*"):
                file.unlink()
        else:
            week_dir.mkdir(parents=True)

        image_paths: list[Path] = []
        for index, item in enumerate(items, start=1):
            output_path = week_dir / f"{index:02d}_{item['name']}.png"
            save_stack(build_item(item), output_path)
            image_paths.append(output_path)

        merge_week_pdf(image_paths, OUTPUT_ROOT / f"{week}_仅包含版.pdf")

    write_summary()


if __name__ == "__main__":
    main()
