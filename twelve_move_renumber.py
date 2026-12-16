#!/usr/bin/env python3
"""🤖 AI利用表記 / AI DISCLOSURE
このプログラムのコードは、OpenAIのChatGPTを利用して作成・編集しました。
仕様の提示、動作確認、修正指示、最終的な採用判断はプロジェクト作者が行っています。
9×9の左右対称な紋を受け取り、同じ紋を作る12桁を逆探索する。

入力形式: '#' と '.' の9文字×9行。左右対称であることが必要。
例: python3 twelve_move_renumber.py pattern.txt

実在する個人番号などは入力せず、架空の紋で使用してください。
"""
from __future__ import annotations

import argparse
from functools import lru_cache
from pathlib import Path

W, H = 5, 9                 # 探索に使う左半分（中心列を含む）
FULL_W = 2 * W - 1          # 入力・表示用の9列
START = (4, 4)
MOVES = ((0, 1), (0, -1), (1, 0), (-1, 0),
         (1, -1), (-1, -1), (1, 1), (-1, 1), (1, -2), (-1, -2))


def bit(x: int, y: int) -> int:
    return 1 << (y * W + x)


def bounce(x: int, y: int, dx: int, dy: int) -> tuple[int, int]:
    if not 0 <= x + dx < W:
        dx = -dx
    if not 0 <= y + dy < H:
        dy = -dy
    return x + dx, y + dy


def transition(i: int, pos: int, digit: int) -> tuple[int, int]:
    """iは0始まり。返り値は(次位置, 2着地点のビット集合)。"""
    x, y = pos % W, pos // W
    dx, dy = MOVES[digit]
    if (i + 1) % 2 == 0:  # 偶数桁目は180度反転
        dx, dy = -dx, -dy
    x, y = bounce(x, y, dx, dy)
    p1 = bit(x, y)
    x, y = bounce(x, y, dx, dy)
    p2 = bit(x, y)
    return y * W + x, p1 | p2


def parse_pattern(path: Path) -> tuple[int, str]:
    """9×9を読み、左右対称性を検証して左半分5×9をビット化する。"""
    rows = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]

    if len(rows) != H or any(len(row) != FULL_W for row in rows):
        raise ValueError("紋は9文字×9行で入力してください")
    if any(ch not in ".#" for row in rows for ch in row):
        raise ValueError("使用できる文字は '.' と '#' だけです")

    for y, row in enumerate(rows, start=1):
        if row != row[::-1]:
            raise ValueError(
                f"入力が左右対称ではありません（{y}行目）。"
                "中心列を軸に左右対称な9×9の紋を指定してください。"
            )

    mask = 0
    for y, row in enumerate(rows):
        # 左5列（中心列を含む）だけを探索対象にする。
        for x, ch in enumerate(row[:W]):
            if ch == "#":
                mask |= bit(x, y)

    if not mask:
        raise ValueError("塗られたマスがありません")
    return mask, "\n".join(rows)


def render(mask: int) -> str:
    """探索用の左半分（中心列を含む5×9）を描画する。"""
    return "\n".join(
        "".join("#" if mask & bit(x, y) else "." for x in range(W))
        for y in range(H)
    )


def render_full(mask: int) -> str:
    """左半分5列を中心線で左右反転し、完成形の9×9を描画する。"""
    rows = []
    for y in range(H):
        left = "".join("#" if mask & bit(x, y) else "." for x in range(W))
        rows.append(left + left[:W - 1][::-1])
    return "\n".join(rows)


def vertical_candidates(target: int):
    """正規化済み紋を、正規化前にあり得る全上下位置へ戻す。"""
    ys = [p // W for p in range(W * H) if target & (1 << p)]
    min_y, max_y = min(ys), max(ys)
    height = max_y - min_y + 1
    canonical_top = (H - height) // 2
    for raw_top in range(H - height + 1):
        shift = raw_top - canonical_top
        raw = 0
        for p in range(W * H):
            if target & (1 << p):
                x, y = p % W, p // W
                raw |= bit(x, y + shift)
        yield raw_top, raw


def solve_one(raw_target: int, node_limit: int):
    """固定された正規化前ターゲットに対し、DFS+失敗状態メモ化で1解を探す。"""
    nodes = 0
    start_pos = START[1] * W + START[0]

    @lru_cache(maxsize=None)
    def reachable(i: int, pos: int) -> int:
        """i桁目以降に、何らかの数字列で踏める可能性があるマスの和集合。"""
        if i == 12:
            return 0
        union = 0
        for d in range(10):
            next_pos, landed = transition(i, pos, d)
            union |= landed | reachable(i + 1, next_pos)
        return union

    failed = set()

    def dfs(i: int, pos: int, remaining: int, prefix: str):
        nonlocal nodes
        nodes += 1
        if nodes > node_limit:
            raise TimeoutError(f"探索上限 {node_limit:,} 状態に到達")
        if i == 12:
            return prefix if remaining == 0 else None
        if remaining.bit_count() > 2 * (12 - i):
            return None
        if remaining & ~reachable(i, pos):
            return None

        key = (i, pos, remaining)
        if key in failed:
            return None

        options = []
        for d in range(10):
            next_pos, landed = transition(i, pos, d)
            if landed & ~raw_target:
                continue
            new_remaining = remaining & ~landed
            gain = remaining.bit_count() - new_remaining.bit_count()
            options.append((-gain, d, next_pos, new_remaining))
        options.sort()

        for _, d, next_pos, new_remaining in options:
            result = dfs(i + 1, next_pos, new_remaining, prefix + str(d))
            if result is not None:
                return result

        failed.add(key)
        return None

    answer = dfs(0, start_pos, raw_target, "")
    return answer, nodes, len(failed)


def forward(digits: str) -> int:
    """探索結果を独立に再生成し、左半分5×9の塗りマスクを返す。"""
    x, y = START
    painted = 0
    for i, ch in enumerate(digits):
        dx, dy = MOVES[int(ch)]
        if (i + 1) % 2 == 0:
            dx, dy = -dx, -dy
        for _ in range(2):
            x, y = bounce(x, y, dx, dy)
            painted |= bit(x, y)
    return painted


def normalize(mask: int) -> int:
    """塗られた範囲を上下中央寄せする。"""
    ys = [p // W for p in range(W * H) if mask & (1 << p)]
    if not ys:
        return 0
    min_y, max_y = min(ys), max(ys)
    top = (H - (max_y - min_y + 1)) // 2
    shift = top - min_y
    out = 0
    for p in range(W * H):
        if mask & (1 << p):
            out |= bit(p % W, p // W + shift)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="9×9の紋から同じ紋を作る12桁を逆探索します。")
    ap.add_argument("pattern", type=Path, help="左右対称な9×9の紋を記したテキストファイル")
    ap.add_argument("--node-limit", type=int, default=5_000_000,
                    help="各上下候補に対する探索状態上限 (default: 5,000,000)")
    args = ap.parse_args()

    try:
        target, input_full = parse_pattern(args.pattern)
    except (OSError, UnicodeError, ValueError) as exc:
        ap.error(str(exc))

    if target.bit_count() > 24:
        print(f"解なし: {target.bit_count()}マスは12桁×2歩の最大24着地を超えています")
        return 0

    print("入力された紋 (9×9・左右対称性確認済み):")
    print(input_full)
    print("\n探索に使う左半分 (5×9):")
    print(render(target))
    print(f"塗りマス数（左半分）: {target.bit_count()}")

    total_nodes = 0
    for raw_top, raw_target in vertical_candidates(target):
        print(f"\n上下位置候補: 上端={raw_top}行")
        try:
            answer, nodes, failed = solve_one(raw_target, args.node_limit)
        except TimeoutError as exc:
            print(f"  {exc}; この候補は未確定")
            continue
        total_nodes += nodes
        print(f"  探索状態数={nodes:,}, 失敗メモ={failed:,}")
        if answer is not None:
            generated = normalize(forward(answer))
            if generated != target:
                raise RuntimeError("内部検証失敗: 順方向結果が目標と一致しません")
            generated_full = render_full(generated)
            if generated_full != input_full:
                raise RuntimeError("内部検証失敗: 9×9の完成形が入力と一致しません")
            print("\n一致する12桁:", answer)
            print("再生成した紋 (9×9):")
            print(generated_full)
            print(f"総探索状態数: {total_nodes:,}")
            return 0

    print("\n探索した範囲では解を確認できませんでした。")
    print("探索上限に達した候補がある場合は、解なしとは断定できません。")
    print(f"完了した候補の総探索状態数: {total_nodes:,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
