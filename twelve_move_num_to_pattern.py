#!/usr/bin/env python3
"""🤖 AI利用表記 / AI DISCLOSURE
このプログラムのコードは、OpenAIのChatGPTを利用して作成・編集しました。
仕様の提示、動作確認、修正指示、最終的な採用判断はプロジェクト作者が行っています。
12桁の数字列から、左右対称化済み9×9の紋を生成する。"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

HALF_WIDTH = 5
FULL_WIDTH = 9
HEIGHT = 9
START = (4, 4)

# (dx, dy); y is positive downward.
MOVES: dict[str, tuple[int, int]] = {
    "0": (0, 1),    # backward
    "1": (0, -1),   # forward
    "2": (1, 0),    # right
    "3": (-1, 0),   # left
    "4": (1, -1),   # right + up
    "5": (-1, -1),  # left + up
    "6": (1, 1),    # right + down
    "7": (-1, 1),   # left + down
    "8": (1, -2),   # right + up 2
    "9": (-1, -2),  # left + up 2
}


def validate_digits(digits: str) -> None:
    if len(digits) != 12 or not digits.isascii() or not digits.isdigit():
        raise ValueError("入力は半角数字ちょうど12桁にしてください")


def bounce_step(x: int, y: int, dx: int, dy: int) -> tuple[int, int]:
    """盤外になる軸だけ移動方向を反転して1歩進む。"""
    if not (0 <= x < HALF_WIDTH and 0 <= y < HEIGHT):
        raise ValueError(f"現在位置が盤外です: {(x, y)}")

    if not 0 <= x + dx < HALF_WIDTH:
        dx = -dx
    if not 0 <= y + dy < HEIGHT:
        dy = -dy

    nx, ny = x + dx, y + dy
    if not (0 <= nx < HALF_WIDTH and 0 <= ny < HEIGHT):
        raise RuntimeError("反射処理後も盤外に出ました")
    return nx, ny


def simulate(digits: str) -> set[tuple[int, int]]:
    """12桁をシミュレートし、塗られた左半分5×9のマス集合を返す。"""
    validate_digits(digits)

    x, y = START
    painted: set[tuple[int, int]] = set()

    for index, digit in enumerate(digits, start=1):
        dx, dy = MOVES[digit]

        # 偶数桁目（1始まり）は180°反転。
        if index % 2 == 0:
            dx, dy = -dx, -dy

        # 同じ移動を2回行い、各着地点を塗る。
        for _ in range(2):
            x, y = bounce_step(x, y, dx, dy)
            painted.add((x, y))

    return painted


def center_vertically(cells: Iterable[tuple[int, int]]) -> set[tuple[int, int]]:
    """占有範囲を縦方向に中央寄せする。余り1行は下側に置く。"""
    cells = set(cells)
    if not cells:
        return set()

    min_y = min(y for _, y in cells)
    max_y = max(y for _, y in cells)
    occupied_height = max_y - min_y + 1

    top = (HEIGHT - occupied_height) // 2
    shift = top - min_y
    return {(x, y + shift) for x, y in cells}


def mirror_left_half(cells: Iterable[tuple[int, int]]) -> set[tuple[int, int]]:
    """5列の左半分を中心線x=4で左右反転し、9列にする。"""
    full: set[tuple[int, int]] = set()
    for x, y in cells:
        full.add((x, y))
        if x != HALF_WIDTH - 1:
            full.add((2 * (HALF_WIDTH - 1) - x, y))
    return full


def render(cells: Iterable[tuple[int, int]], width: int, height: int) -> str:
    cells = set(cells)
    return "\n".join(
        "".join("#" if (x, y) in cells else "." for x in range(width))
        for y in range(height)
    )


def generate_pattern(digits: str) -> str:
    """数字列から中央寄せ・左右対称化済み9×9テキストを生成する。"""
    raw_left = simulate(digits)
    centered_left = center_vertically(raw_left)
    full = mirror_left_half(centered_left)
    return render(full, FULL_WIDTH, HEIGHT)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="12桁の数字列から左右対称化済み9×9の紋をTXTファイルに出力します。"
    )
    parser.add_argument(
        "digits",
        help="半角数字12桁（実在する個人番号などは使用しないでください）",
    )
    parser.add_argument(
        "-o", "--output", default="pattern.txt",
        help="出力先TXTファイル（既定: pattern.txt）",
    )
    args = parser.parse_args()

    try:
        pattern = generate_pattern(args.digits)
        output_path = Path(args.output)
        output_path.write_text(pattern + "\n", encoding="utf-8", newline="\n")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    print(pattern)
    print(f"\n9×9の紋を出力しました: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
