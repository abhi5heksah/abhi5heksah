#!/usr/bin/env python3
"""
STARK ARCADE // AVENGERS vs THANOS — Live Infinity Connect-4 Engine & SVG Renderer.

Visitors play directly from @abhi5heksah's GitHub Profile README by clicking a
column badge (opening a pre-filled issue `arcade:drop:<1-7>` or `arcade:reset`).
`.github/workflows/arcade-game.yml` runs this script, validates the move, executes
Thanos's 4-ply Alpha-Beta Minimax counter-move, saves `assets/game_state.json`,
and regenerates `assets/game-board-dark.svg` & `assets/game-board-light.svg`.
"""
import argparse
import html
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent
STATE_PATH = ASSETS_DIR / "game_state.json"

sys.path.insert(0, str(ASSETS_DIR))
import fonts  # noqa: E402

ROWS = 6
COLS = 7
EMPTY = 0
AVENGERS = 1  # Visitor (Cyan Arc Reactor)
THANOS = 2    # AI (Gold/Magenta Infinity Gauntlet)

REPO_URL = "https://github.com/abhi5heksah/abhi5heksah"
ARCADE_WEB_URL = (
    "https://htmlpreview.github.io/?"
    "https://github.com/abhi5heksah/abhi5heksah/blob/main/arcade/index.html"
)

DARK = dict(
    bg="#0b0d13",
    panel_top="#151926",
    panel_bot="#0e111a",
    card="#171b28",
    tile="#1d2233",
    slot="#0c0f18",
    border="#272e42",
    ink="#eef1f7",
    muted="#8b93a7",
    faint="#586075",
    cyan="#00e5ff",
    blue="#4aa8ff",
    red="#e2383f",
    gold="#ffb52e",
    orange="#ff7a1a",
    green="#2fd48a",
    pink="#ff4d94",
    purple="#a855f7",
    dot_opacity="0.05",
)

LIGHT = dict(
    bg="#f4f6fb",
    panel_top="#ffffff",
    panel_bot="#edf2fa",
    card="#ffffff",
    tile="#f7f9fe",
    slot="#e8eef8",
    border="#d4dce9",
    ink="#111827",
    muted="#4b5563",
    faint="#9ca3af",
    cyan="#0284c7",
    blue="#2563eb",
    red="#dc2626",
    gold="#d97706",
    orange="#ea580c",
    green="#059669",
    pink="#db2777",
    purple="#7c3aed",
    dot_opacity="0.06",
)


def esc(s):
    return html.escape(str(s), quote=True)


def sanitize_player(name):
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", (name or "").lstrip("@"))
    return cleaned[:39] or "guest-avenger"


def default_state():
    # Seed Round #1 with 2 opening center moves so visitors immediately see both
    # energy cores and have a live mid-board battle ready to join.
    board = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
    board[5][3] = AVENGERS  # Row 5, Col 4 (1-based)
    board[4][3] = THANOS    # Row 4, Col 4 (1-based)
    return {
        "round": 1,
        "status": "playing",  # playing | avengers_win | thanos_win | draw
        "winner": None,
        "win_cells": [],
        "board": board,
        "last_human_move": {"row": 5, "col": 3, "player": "abhi5heksah"},
        "last_ai_move": {"row": 4, "col": 3},
        "last_player": "abhi5heksah",
        "stats": {
            "avengers_wins": 0,
            "thanos_wins": 0,
            "draws": 0,
            "total_moves": 2,
            "visitors": ["abhi5heksah"],
        },
        "history": [
            {"round": 1, "actor": "Thanos AI", "col": 4, "kind": "ai"},
            {"round": 1, "actor": "@abhi5heksah", "col": 4, "kind": "human"},
        ],
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def load_state():
    if not STATE_PATH.exists():
        return default_state()
    try:
        data = json.loads(STATE_PATH.read_text("utf-8"))
        if not isinstance(data.get("board"), list) or len(data["board"]) != ROWS:
            return default_state()
        return data
    except (OSError, json.JSONDecodeError):
        return default_state()


def save_state(state):
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Connect-4 Game Rules & 4-Ply Alpha-Beta Thanos AI
# ---------------------------------------------------------------------------
def valid_cols(board):
    order = [3, 2, 4, 1, 5, 0, 6]
    return [c for c in order if board[0][c] == EMPTY]


def drop_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return -1


def find_win(board, piece):
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return [[r, c + i] for i in range(4)]
    # Vertical
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r + i][c] == piece for i in range(4)):
                return [[r + i, c] for i in range(4)]
    # Positive diag
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return [[r + i, c + i] for i in range(4)]
    # Negative diag
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return [[r - i, c + i] for i in range(4)]
    return []


def score_window(win):
    ai_cnt = win.count(THANOS)
    hu_cnt = win.count(AVENGERS)
    emp_cnt = win.count(EMPTY)
    if ai_cnt == 4:
        return 10000
    if hu_cnt == 4:
        return -10000
    score = 0
    if ai_cnt == 3 and emp_cnt == 1:
        score += 18
    elif ai_cnt == 2 and emp_cnt == 2:
        score += 4
    if hu_cnt == 3 and emp_cnt == 1:
        score -= 22
    elif hu_cnt == 2 and emp_cnt == 2:
        score -= 3
    return score


def evaluate_board(board):
    score = 0
    center = [board[r][COLS // 2] for r in range(ROWS)]
    score += center.count(THANOS) * 5 - center.count(AVENGERS) * 3
    for r in range(ROWS):
        row = board[r]
        for c in range(COLS - 3):
            score += score_window(row[c : c + 4])
    for c in range(COLS):
        col = [board[r][c] for r in range(ROWS)]
        for r in range(ROWS - 3):
            score += score_window(col[r : r + 4])
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += score_window([board[r + i][c + i] for i in range(4)])
            score += score_window([board[r + 3 - i][c + i] for i in range(4)])
    return score


def minimax(board, depth, alpha, beta, maximizing):
    vc = valid_cols(board)
    if find_win(board, THANOS):
        return (None, 1000000 + depth)
    if find_win(board, AVENGERS):
        return (None, -1000000 - depth)
    if not vc:
        return (None, 0)
    if depth == 0:
        return (None, evaluate_board(board))

    best_col = vc[0]
    if maximizing:
        val = -math.inf
        for col in vc:
            r = drop_row(board, col)
            board[r][col] = THANOS
            _, new_score = minimax(board, depth - 1, alpha, beta, False)
            board[r][col] = EMPTY
            if new_score > val:
                val = new_score
                best_col = col
            alpha = max(alpha, val)
            if alpha >= beta:
                break
        return best_col, val
    else:
        val = math.inf
        for col in vc:
            r = drop_row(board, col)
            board[r][col] = AVENGERS
            _, new_score = minimax(board, depth - 1, alpha, beta, True)
            board[r][col] = EMPTY
            if new_score < val:
                val = new_score
                best_col = col
            beta = min(beta, val)
            if alpha >= beta:
                break
        return best_col, val


def threat_level(board):
    """Count max contiguous Thanos pieces in open 4-windows (0..6 Infinity Stones)."""
    best = 0
    windows = []
    for r in range(ROWS):
        for c in range(COLS - 3):
            windows.append(board[r][c : c + 4])
    for c in range(COLS):
        for r in range(ROWS - 3):
            windows.append([board[r + i][c] for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            windows.append([board[r + i][c + i] for i in range(4)])
            windows.append([board[r + 3 - i][c + i] for i in range(4)])
    thanos_pairs = 0
    for w in windows:
        if AVENGERS not in w:
            cnt = w.count(THANOS)
            if cnt > best:
                best = cnt
            if cnt >= 2:
                thanos_pairs += 1
    stones = min(6, max(1 if any(THANOS in r for r in board) else 0, best + (1 if thanos_pairs >= 2 else 0)))
    return stones


def reset_round(state, actor=None):
    new_round = state.get("round", 1) + 1
    stats = state.get("stats", default_state()["stats"])
    history = state.get("history", [])[:6]
    if actor:
        history.insert(0, {"round": new_round, "actor": f"@{actor}", "col": 0, "kind": "reset"})
    new_state = {
        "round": new_round,
        "status": "playing",
        "winner": None,
        "win_cells": [],
        "board": [[EMPTY for _ in range(COLS)] for _ in range(ROWS)],
        "last_human_move": None,
        "last_ai_move": None,
        "last_player": actor or state.get("last_player", "abhi5heksah"),
        "stats": stats,
        "history": history[:6],
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
    return new_state


def apply_move(state, col_1based, raw_player):
    player = sanitize_player(raw_player)
    if col_1based < 1 or col_1based > COLS:
        return state, False, f"Column `{col_1based}` is out of bounds. Choose columns **1–7**."

    # If the previous round already finished, seamlessly open a fresh round with this move!
    if state.get("status") != "playing":
        state = reset_round(state, actor=None)

    col = col_1based - 1
    board = state["board"]
    r = drop_row(board, col)
    if r == -1:
        avail = [str(c + 1) for c in range(COLS) if board[0][c] == EMPTY]
        avail_txt = ", ".join(avail) if avail else "none (board full — click New Game)"
        return state, False, f"Column **{col_1based}** is already full! Available columns: **{avail_txt}**."

    board[r][col] = AVENGERS
    rnd = state["round"]
    stats = state["stats"]
    stats["total_moves"] = stats.get("total_moves", 0) + 1
    visitors = list(dict.fromkeys([player] + stats.get("visitors", [])))[:50]
    stats["visitors"] = visitors
    state["last_human_move"] = {"row": r, "col": col, "player": player}
    state["last_ai_move"] = None
    state["last_player"] = player
    state["history"].insert(0, {"round": rnd, "actor": f"@{player}", "col": col_1based, "kind": "human"})

    win_cells = find_win(board, AVENGERS)
    if win_cells:
        state["status"] = "avengers_win"
        state["winner"] = f"@{player}"
        state["win_cells"] = win_cells
        stats["avengers_wins"] = stats.get("avengers_wins", 0) + 1
        state["history"] = state["history"][:6]
        state["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        return (
            state,
            True,
            f"🦾 **AVENGERS VICTORY!** `@{player}` dropped into **Column {col_1based}** and connected 4!\n\n"
            f"The live game board on [abhi5heksah's profile]({REPO_URL}) has been updated. Click any column below on the README to start Round #{rnd + 1}!",
        )

    if not valid_cols(board):
        state["status"] = "draw"
        stats["draws"] = stats.get("draws", 0) + 1
        state["history"] = state["history"][:6]
        state["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        return (
            state,
            True,
            f"⚡ **STALEMATE!** `@{player}` filled **Column {col_1based}** — the board is locked in a draw!",
        )

    # Thanos AI counter-move (depth 4 alpha-beta minimax)
    ai_col, _ = minimax(board, 4, -math.inf, math.inf, True)
    ai_r = drop_row(board, ai_col)
    board[ai_r][ai_col] = THANOS
    stats["total_moves"] += 1
    state["last_ai_move"] = {"row": ai_r, "col": ai_col}
    state["history"].insert(0, {"round": rnd, "actor": "Thanos AI", "col": ai_col + 1, "kind": "ai"})

    ai_win = find_win(board, THANOS)
    if ai_win:
        state["status"] = "thanos_win"
        state["winner"] = "Thanos AI"
        state["win_cells"] = ai_win
        stats["thanos_wins"] = stats.get("thanos_wins", 0) + 1
        msg = (
            f"🟣 **THANOS SNAPPED!** You dropped into **Column {col_1based}**, and Thanos countered into **Column {ai_col + 1}** to connect 4!\n\n"
            f"Check the updated board on [abhi5heksah's profile]({REPO_URL}) and click any column to launch a rematch!"
        )
    elif not valid_cols(board):
        state["status"] = "draw"
        stats["draws"] = stats.get("draws", 0) + 1
        msg = f"⚡ **STALEMATE!** You played **Column {col_1based}** and Thanos closed the grid at **Column {ai_col + 1}**."
    else:
        msg = (
            f"⚡ **Move Accepted!** `@{player}` dropped an **Arc-Reactor Core** into **Column {col_1based}**.\n"
            f"🟣 **Thanos AI** countered into **Column {ai_col + 1}**.\n\n"
            f"Refresh [abhi5heksah's profile]({REPO_URL}) to see the live updated board!"
        )

    state["history"] = state["history"][:6]
    state["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return state, True, msg


# ---------------------------------------------------------------------------
# SVG Stark HUD Board Renderer (Dark & Light Themes)
# ---------------------------------------------------------------------------
def build_svg(state, p, mode):
    W, H = 1200, 492
    pid = f"gm{mode[0]}"
    dot_fill = "#ffffff" if p is DARK else "#0f172a"
    board = state["board"]
    stats = state["stats"]
    status = state["status"]
    rnd = state["round"]
    av_wins = stats.get("avengers_wins", 0)
    th_wins = stats.get("thanos_wins", 0)
    draws = stats.get("draws", 0)
    total_moves = stats.get("total_moves", 0)
    visitor_cnt = len(stats.get("visitors", []))

    win_set = {tuple(cell) for cell in state.get("win_cells", [])}
    lh = state.get("last_human_move")
    la = state.get("last_ai_move")
    lh_pos = (lh["row"], lh["col"]) if lh else None
    la_pos = (la["row"], la["col"]) if la else None

    # Status pill text & color
    if status == "avengers_win":
        st_label = f"AVENGERS VICTORY · {state.get('winner', '@hero')}"
        st_col = p["green"]
    elif status == "thanos_win":
        st_label = "THANOS SNAPPED · REMATCH READY"
        st_col = p["pink"]
    elif status == "draw":
        st_label = "MULTIVERSE DRAW · CLICK COL TO REPLAY"
        st_col = p["gold"]
    else:
        st_label = "YOUR TURN · PICK A COLUMN BELOW"
        st_col = p["cyan"]

    stones_lit = 6 if status == "thanos_win" else threat_level(board)
    stones = [
        ("SPACE", p["blue"]),
        ("MIND", p["gold"]),
        ("REALITY", p["red"]),
        ("POWER", p["purple"]),
        ("TIME", p["green"]),
        ("SOUL", p["orange"]),
    ]

    # Grid geometry inside center panel (x=340..860, y=72..466)
    gx, gy = 368, 122
    cell_w, cell_h = 68, 52
    grid_w, grid_h = COLS * cell_w, ROWS * cell_h  # 476 x 312

    cells_svg = []
    # Subtle column hover stripes & column headers
    for c in range(COLS):
        cx = gx + c * cell_w + cell_w / 2
        is_full = board[0][c] != EMPTY
        hdr_col = p["faint"] if is_full else p["cyan"]
        hdr_op = "0.28" if is_full else "0.95"
        cells_svg.append(
            f'<rect x="{gx + c * cell_w + 4}" y="{gy - 34}" width="{cell_w - 8}" height="24" rx="7" '
            f'fill="{p["tile"]}" stroke="{hdr_col}" stroke-opacity="{hdr_op}" stroke-width="1"/>'
            f'<text class="jbb" x="{cx}" y="{gy - 18}" font-size="10.5" fill="{hdr_col}" '
            f'fill-opacity="{hdr_op}" text-anchor="middle">COL {c + 1}</text>'
        )

    for r in range(ROWS):
        for c in range(COLS):
            cx = gx + c * cell_w + cell_w / 2
            cy = gy + r * cell_h + cell_h / 2
            val = board[r][c]
            is_win = (r, c) in win_set
            is_last_h = lh_pos == (r, c)
            is_last_a = la_pos == (r, c)

            # Recessed slot
            cells_svg.append(
                f'<circle cx="{cx}" cy="{cy}" r="19" fill="{p["slot"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
            )

            if val == AVENGERS:
                ring_col = p["green"] if is_win else p["cyan"]
                cells_svg.append(
                    f'<circle cx="{cx}" cy="{cy}" r="16.5" fill="url(#{pid}av)" stroke="{ring_col}" stroke-width="{2.2 if (is_win or is_last_h) else 1.4}"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="8.5" fill="none" stroke="#ffffff" stroke-opacity="0.7" stroke-width="1.3"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="4.2" fill="#ffffff" fill-opacity="0.92"/>'
                )
                if is_last_h or is_win:
                    cells_svg.append(
                        f'<circle cx="{cx}" cy="{cy}" r="20.5" fill="none" stroke="{ring_col}" stroke-width="1.5" stroke-dasharray="4 3">'
                        f'<animate attributeName="stroke-opacity" values="0.95;0.25;0.95" dur="1.8s" repeatCount="indefinite"/></circle>'
                    )
            elif val == THANOS:
                ring_col = p["gold"] if is_win else p["pink"]
                cells_svg.append(
                    f'<circle cx="{cx}" cy="{cy}" r="16.5" fill="url(#{pid}th)" stroke="{ring_col}" stroke-width="{2.2 if (is_win or is_last_a) else 1.4}"/>'
                    f'<polygon points="{cx},{cy-7.5} {cx+6.5},{cy} {cx},{cy+7.5} {cx-6.5},{cy}" fill="#ffffff" fill-opacity="0.88"/>'
                )
                if is_last_a or is_win:
                    cells_svg.append(
                        f'<circle cx="{cx}" cy="{cy}" r="20.5" fill="none" stroke="{ring_col}" stroke-width="1.5" stroke-dasharray="4 3">'
                        f'<animate attributeName="stroke-opacity" values="0.95;0.25;0.95" dur="1.8s" repeatCount="indefinite"/></circle>'
                    )

    # Winning 4-in-a-row laser beam
    win_beam = ""
    if len(state.get("win_cells", [])) == 4:
        c0 = state["win_cells"][0]
        c3 = state["win_cells"][3]
        x1 = gx + c0[1] * cell_w + cell_w / 2
        y1 = gy + c0[0] * cell_h + cell_h / 2
        x2 = gx + c3[1] * cell_w + cell_w / 2
        y2 = gy + c3[0] * cell_h + cell_h / 2
        beam_col = p["green"] if status == "avengers_win" else p["gold"]
        win_beam = (
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{beam_col}" '
            f'stroke-width="4.5" stroke-linecap="round" stroke-opacity="0.85">'
            f'<animate attributeName="stroke-opacity" values="0.95;0.4;0.95" dur="1.2s" repeatCount="indefinite"/></line>'
        )

    # Recent move feed (left bottom card)
    feed_rows = []
    for idx, item in enumerate(state.get("history", [])[:5]):
        ry = 304 + idx * 29
        kind = item.get("kind", "human")
        actor = esc(item.get("actor", "guest"))[:22]
        col_num = item.get("col", 0)
        badge_col = p["cyan"] if kind == "human" else (p["pink"] if kind == "ai" else p["gold"])
        act_txt = "NEW ROUND" if kind == "reset" else f"COL {col_num}"
        feed_rows.append(
            f'<rect x="44" y="{ry - 14}" width="268" height="22" rx="6" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width=".8"/>'
            f'<circle cx="56" cy="{ry - 3}" r="3.4" fill="{badge_col}"/>'
            f'<text class="jb" x="66" y="{ry + 0.5}" font-size="10.2" fill="{p["ink"]}">{actor}</text>'
            f'<text class="jbb" x="302" y="{ry + 0.5}" font-size="9.5" fill="{badge_col}" text-anchor="end">{act_txt}</text>'
        )

    # Infinity stones on right panel
    stones_svg = []
    for idx, (sname, scol) in enumerate(stones):
        col_i = idx % 3
        row_i = idx // 3
        sx = 896 + col_i * 88
        sy = 236 + row_i * 42
        active = idx < stones_lit
        op = "1" if active else "0.22"
        stones_svg.append(
            f'<rect x="{sx}" y="{sy}" width="80" height="32" rx="8" fill="{p["tile"]}" '
            f'stroke="{scol if active else p["border"]}" stroke-opacity="{op}" stroke-width="1.2"/>'
            f'<circle cx="{sx + 14}" cy="{sy + 16}" r="5" fill="{scol}" fill-opacity="{op}"/>'
            f'<text class="jbb" x="{sx + 25}" y="{sy + 19.5}" font-size="9" fill="{p["ink"] if active else p["muted"]}" fill-opacity="{op}">{sname}</text>'
        )

    style = (
        f"<style>{fonts.FONT_CSS}\n"
        "text{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".sg{font-family:'SG','Segoe UI',Helvetica,Arial,sans-serif;font-weight:700}\n"
        ".jb{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace}\n"
        ".jbb{font-family:'JBMB',ui-monospace,Menlo,Consolas,monospace;font-weight:700}\n"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" '
        f'role="img" aria-label="Stark Arcade Live Infinity Connect-4 Game Board">'
        f'<defs>'
        f'<linearGradient id="{pid}p" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["panel_top"]}"/><stop offset="1" stop-color="{p["panel_bot"]}"/></linearGradient>'
        f'<linearGradient id="{pid}e" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{p["cyan"]}" stop-opacity=".7"/>'
        f'<stop offset=".5" stop-color="{p["border"]}"/>'
        f'<stop offset="1" stop-color="{p["pink"]}" stop-opacity=".65"/></linearGradient>'
        f'<radialGradient id="{pid}av" cx="35%" cy="32%" r="70%">'
        f'<stop offset="0" stop-color="#b8f9ff"/><stop offset="0.55" stop-color="{p["cyan"]}"/><stop offset="1" stop-color="{p["blue"]}"/></radialGradient>'
        f'<radialGradient id="{pid}th" cx="35%" cy="32%" r="70%">'
        f'<stop offset="0" stop-color="#ffe5a3"/><stop offset="0.55" stop-color="{p["pink"]}"/><stop offset="1" stop-color="{p["purple"]}"/></radialGradient>'
        f'<pattern id="{pid}d" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r=".9" fill="{dot_fill}" fill-opacity="{p["dot_opacity"]}"/></pattern>'
        f'</defs>'
        f'{style}'
        # Outer panel
        f'<rect width="{W}" height="{H}" rx="24" fill="url(#{pid}p)"/>'
        f'<rect width="{W}" height="{H}" rx="24" fill="url(#{pid}d)"/>'
        f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="23.25" fill="none" stroke="url(#{pid}e)" stroke-width="1.5"/>'
        # Corner HUD brackets
        f'<g fill="none" stroke="{p["cyan"]}" stroke-width="1.8" stroke-opacity="0.55" stroke-linecap="square">'
        f'<path d="M14 34V14H34"/><path d="M{W-34} 14H{W-14}V34"/>'
        f'<path d="M14 {H-34}V{H-14}H34"/><path d="M{W-34} {H-14}H{W-14}V{H-34}"/>'
        f'</g>'
        # Header Bar
        f'<rect x="28" y="22" width="1144" height="44" rx="12" fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<circle cx="48" cy="44" r="5" fill="{st_col}">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="1.5s" repeatCount="indefinite"/></circle>'
        f'<text class="sg" x="62" y="49" font-size="14.5" fill="{p["ink"]}">STARK ARCADE // AVENGERS vs THANOS</text>'
        f'<rect x="380" y="31" width="96" height="26" rx="7" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="428" y="48" font-size="10.5" fill="{p["gold"]}" text-anchor="middle">ROUND #{rnd}</text>'
        f'<rect x="486" y="31" width="108" height="26" rx="7" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jbb" x="540" y="48" font-size="10.5" fill="{p["muted"]}" text-anchor="middle">{total_moves} MOVES</text>'
        f'<rect x="850" y="30" width="308" height="28" rx="8" fill="{p["tile"]}" stroke="{st_col}" stroke-opacity="0.7" stroke-width="1.1"/>'
        f'<text class="jbb" x="1004" y="48" font-size="10.2" fill="{st_col}" text-anchor="middle">{esc(st_label)}</text>'
        # Left Card: Live Scoreboard + Visitor Log
        f'<rect x="28" y="80" width="300" height="384" rx="16" fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
        f'<text class="jbb" x="46" y="106" font-size="10.5" fill="{p["cyan"]}" letter-spacing="1.2">MATCH TELEMETRY</text>'
        # Team cards
        f'<rect x="44" y="118" width="128" height="72" rx="10" fill="{p["tile"]}" stroke="{p["cyan"]}" stroke-opacity="0.5" stroke-width="1.1"/>'
        f'<circle cx="62" cy="136" r="6" fill="url(#{pid}av)"/>'
        f'<text class="jbb" x="74" y="140" font-size="10" fill="{p["cyan"]}">AVENGERS</text>'
        f'<text class="sg" x="108" y="172" font-size="25" fill="{p["ink"]}" text-anchor="middle">{av_wins}</text>'
        f'<text class="jb" x="108" y="184" font-size="8.5" fill="{p["muted"]}" text-anchor="middle">VISITOR WINS</text>'
        f'<rect x="184" y="118" width="128" height="72" rx="10" fill="{p["tile"]}" stroke="{p["pink"]}" stroke-opacity="0.5" stroke-width="1.1"/>'
        f'<circle cx="202" cy="136" r="6" fill="url(#{pid}th)"/>'
        f'<text class="jbb" x="214" y="140" font-size="10" fill="{p["pink"]}">THANOS AI</text>'
        f'<text class="sg" x="248" y="172" font-size="25" fill="{p["ink"]}" text-anchor="middle">{th_wins}</text>'
        f'<text class="jb" x="248" y="184" font-size="8.5" fill="{p["muted"]}" text-anchor="middle">AI WINS · {draws}D</text>'
        # Player legend
        f'<rect x="44" y="202" width="268" height="44" rx="9" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jb" x="56" y="220" font-size="9.5" fill="{p["muted"]}">LAST CHALLENGER</text>'
        f'<text class="jbb" x="56" y="236" font-size="11.5" fill="{p["gold"]}">@{esc(state.get("last_player", "abhi5heksah"))}</text>'
        f'<text class="jb" x="302" y="236" font-size="9.5" fill="{p["green"]}" text-anchor="end">{visitor_cnt} HEROES</text>'
        # Visitor move log
        f'<text class="jbb" x="46" y="274" font-size="10.2" fill="{p["muted"]}" letter-spacing="1.1">RECENT BATTLE LOG</text>'
        + "".join(feed_rows) +
        f'<text class="jb" x="178" y="452" font-size="9" fill="{p["faint"]}" text-anchor="middle">UPDATED {esc(state.get("updated_at", ""))}</text>'
        # Center Card: Holographic 7x6 Connect-4 Grid
        f'<rect x="346" y="80" width="520" height="384" rx="16" fill="{p["card"]}" stroke="{p["cyan"]}" stroke-opacity="0.35" stroke-width="1.3"/>'
        f'<rect x="{gx - 6}" y="{gy - 4}" width="{grid_w + 12}" height="{grid_h + 12}" rx="12" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
        + "".join(cells_svg)
        + win_beam
        + f'<text class="jb" x="606" y="452" font-size="9.8" fill="{p["muted"]}" text-anchor="middle">'
        f'CONNECT 4 CORES VERTICALLY, HORIZONTALLY OR DIAGONALLY TO BEAT THANOS</text>'
        # Right Card: Infinity Threat + How to Play
        f'<rect x="884" y="80" width="288" height="384" rx="16" fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1.2"/>'
        f'<text class="jbb" x="902" y="106" font-size="10.5" fill="{p["gold"]}" letter-spacing="1.2">GAUNTLET THREAT LEVEL</text>'
        f'<rect x="900" y="118" width="256" height="62" rx="10" fill="{p["tile"]}" stroke="{p["border"]}" stroke-width="1"/>'
        f'<text class="jb" x="914" y="138" font-size="9.5" fill="{p["muted"]}">ENGINE: 4-PLY ALPHA-BETA MINIMAX</text>'
        f'<text class="jbb" x="914" y="156" font-size="11.5" fill="{p["ink"]}">INFINITY STONES ARMED: {stones_lit} / 6</text>'
        f'<rect x="914" y="164" width="228" height="6" rx="3" fill="{p["slot"]}"/>'
        f'<rect x="914" y="164" width="{int(228 * stones_lit / 6)}" height="6" rx="3" fill="{p["pink"]}"/>'
        f'<text class="jbb" x="902" y="216" font-size="10" fill="{p["muted"]}" letter-spacing="1">INFINITY MATRIX</text>'
        + "".join(stones_svg) +
        f'<rect x="898" y="330" width="258" height="120" rx="12" fill="{p["tile"]}" stroke="{p["cyan"]}" stroke-opacity="0.35" stroke-width="1"/>'
        f'<text class="jbb" x="912" y="352" font-size="10.2" fill="{p["cyan"]}">HOW TO PLAY (IN README)</text>'
        f'<text class="jb" x="912" y="372" font-size="9.6" fill="{p["ink"]}">1. Click any COL 1–7 badge below</text>'
        f'<text class="jb" x="912" y="390" font-size="9.6" fill="{p["ink"]}">2. Click "Submit new issue" on GitHub</text>'
        f'<text class="jb" x="912" y="408" font-size="9.6" fill="{p["ink"]}">3. Thanos counters in ~15 seconds!</text>'
        f'<text class="jb" x="912" y="434" font-size="9.2" fill="{p["gold"]}">Or launch 60fps HTML5 Arcade above</text>'
        f'</svg>'
    )


def render_all(state):
    (ASSETS_DIR / "game-board-dark.svg").write_text(build_svg(state, DARK, "dark"), encoding="utf-8")
    (ASSETS_DIR / "game-board-light.svg").write_text(build_svg(state, LIGHT, "light"), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Stark Arcade Connect-4 engine")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("render")

    mv = sub.add_parser("move")
    mv.add_argument("--col", type=int, required=True)
    mv.add_argument("--player", default="guest-avenger")
    mv.add_argument("--comment-out", default="")

    rs = sub.add_parser("reset")
    rs.add_argument("--player", default="guest-avenger")
    rs.add_argument("--comment-out", default="")

    args = parser.parse_args()
    state = load_state()

    if args.cmd == "move":
        state, ok, msg = apply_move(state, args.col, args.player)
        save_state(state)
        render_all(state)
        if args.comment_out:
            Path(args.comment_out).write_text(msg + "\n", encoding="utf-8")
        print(msg)
    elif args.cmd == "reset":
        player = sanitize_player(args.player)
        state = reset_round(state, actor=player)
        save_state(state)
        render_all(state)
        msg = (
            f"🔄 **Round #{state['round']} Initialized!** Board reset by `@{player}`.\n\n"
            f"Drop the opening core from [abhi5heksah's profile]({REPO_URL})!"
        )
        if args.comment_out:
            Path(args.comment_out).write_text(msg + "\n", encoding="utf-8")
        print(msg)
    else:
        if not STATE_PATH.exists():
            save_state(state)
        render_all(state)
        print("Rendered game-board-dark.svg and game-board-light.svg")


if __name__ == "__main__":
    main()
