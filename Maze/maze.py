#!/usr/bin/env python3
"""Maze Game - Help Mouse (M) reach the Cheese (C)!

Controls:
  W / Up Arrow    - Move up
  S / Down Arrow  - Move down
  A / Left Arrow  - Move left
  D / Right Arrow - Move right
  H               - Toggle hint path
  P               - Auto-solve (animated)
  Q / Esc         - Quit
"""

import random
import sys
import os
import time
from collections import deque

# ANSI color codes
RESET   = '\033[0m'
BOLD    = '\033[1m'
DIM     = '\033[2m'
RED     = '\033[91m'
GREEN   = '\033[92m'
YELLOW  = '\033[93m'
MAGENTA = '\033[95m'
CYAN    = '\033[96m'
WHITE   = '\033[97m'

USE_COLOR = hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()


def paint(text, *codes):
    """Wrap text in ANSI codes if the terminal supports color."""
    if USE_COLOR:
        return ''.join(codes) + text + RESET
    return text


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def getch():
    """Read a single keypress without requiring Enter."""
    try:
        import tty
        import termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == '\x1b':
                ch2 = sys.stdin.read(1)
                ch3 = sys.stdin.read(1)
                if ch2 == '[':
                    return {'A': 'w', 'B': 's', 'C': 'd', 'D': 'a'}.get(ch3, '\x1b')
                return '\x1b'
            return ch.lower()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
    except ImportError:
        import msvcrt
        ch = msvcrt.getch()
        if ch in (b'\x00', b'\xe0'):
            ch2 = msvcrt.getch()
            return {b'H': 'w', b'P': 's', b'M': 'd', b'K': 'a'}.get(ch2, '')
        try:
            return ch.decode('utf-8').lower()
        except UnicodeDecodeError:
            return ''


def generate_maze(n):
    """
    Generate a perfect maze using iterative DFS backtracking.
    Grid is (2n+1) x (2n+1): rooms sit at odd indices, walls at even indices.
    Returns (grid, rows, cols).
    """
    rows, cols = 2 * n + 1, 2 * n + 1
    grid = [['X'] * cols for _ in range(rows)]

    grid[1][1] = 'O'
    stack = [(1, 1)]

    while stack:
        r, c = stack[-1]
        dirs = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        random.shuffle(dirs)
        moved = False
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and grid[nr][nc] == 'X':
                # Carve through the wall between current cell and neighbor
                grid[r + dr // 2][c + dc // 2] = 'O'
                grid[nr][nc] = 'O'
                stack.append((nr, nc))
                moved = True
                break
        if not moved:
            stack.pop()

    return grid, rows, cols


def bfs_path(grid, rows, cols, start, end):
    """Return shortest path from start to end as a list of (row, col) tuples."""
    queue = deque([(start, [start])])
    visited = {start}
    while queue:
        (r, c), path = queue.popleft()
        if (r, c) == end:
            return path
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols
                    and (nr, nc) not in visited
                    and grid[nr][nc] != 'X'):
                visited.add((nr, nc))
                queue.append(((nr, nc), path + [(nr, nc)]))
    return []


def draw_maze(grid, rows, cols, mouse, cheese, moves,
              trail=None, hints=None, msg=''):
    """Render the full maze with current game state."""
    clear()
    trail_set = set(trail) if trail else set()
    hint_set  = set(hints)  if hints  else set()

    print(paint(" ╔══════════════════════════════════════╗ ", CYAN))
    print(paint(" ║          M A Z E   G A M E           ║ ", CYAN + BOLD))
    print(paint(" ╚══════════════════════════════════════╝ ", CYAN))
    print(
        f" Moves: {paint(str(moves), YELLOW + BOLD)}  "
        f"[{paint('WASD', GREEN)}/{paint('↑↓←→', GREEN)}] Move  "
        f"[{paint('H', MAGENTA)}] Hint  "
        f"[{paint('P', CYAN)}] Auto-solve  "
        f"[{paint('Q', RED)}] Quit"
    )
    print()

    for row_i in range(rows):
        line = "  "
        for col_i in range(cols):
            pos  = (row_i, col_i)
            cell = grid[row_i][col_i]

            if pos == mouse:
                line += paint('M ', YELLOW + BOLD)
            elif pos == cheese:
                line += paint('C ', GREEN + BOLD)
            elif cell == 'X':
                line += paint('X ', WHITE + DIM)
            elif pos in hint_set:
                line += paint('* ', CYAN)
            elif pos in trail_set:
                line += paint('. ', DIM)
            else:
                line += 'O '
        print(line)

    print()
    if msg:
        print(f"  {msg}")
    else:
        print(
            f"  Guide {paint('M', YELLOW + BOLD)} (Mouse) "
            f"to {paint('C', GREEN + BOLD)} (Cheese)!"
        )
    print()


def auto_solve(grid, rows, cols, mouse, cheese, trail):
    """Animate the BFS solution path step by step."""
    path = bfs_path(grid, rows, cols, mouse, cheese)
    if not path:
        return

    current_trail = list(trail)
    try:
        for step, pos in enumerate(path):
            draw_maze(
                grid, rows, cols, pos, cheese,
                len(current_trail) + step,
                trail=current_trail,
                msg=paint("Auto-solving...  Ctrl+C to stop", MAGENTA)
            )
            if step < len(path) - 1:
                current_trail.append(pos)
            time.sleep(0.15)

        draw_maze(
            grid, rows, cols, cheese, cheese,
            len(current_trail) + len(path) - 1,
            trail=current_trail,
            msg=paint("Reached the Cheese!", GREEN + BOLD)
        )
        time.sleep(2)
    except KeyboardInterrupt:
        pass


def play_game(n):
    """Run one round of the maze game. Returns True to play again, False to quit."""
    grid, rows, cols = generate_maze(n)
    start = (1, 1)
    end   = (rows - 2, cols - 2)
    grid[end[0]][end[1]] = 'C'

    mouse     = start
    moves     = 0
    trail     = []
    hints     = None
    show_hint = False

    draw_maze(grid, rows, cols, mouse, end, moves)

    MOVE_KEYS = {'w': (-1, 0), 's': (1, 0), 'a': (0, -1), 'd': (0, 1)}

    while True:
        key = getch()

        if key in ('q', '\x1b'):
            return False

        if key == 'h':
            show_hint = not show_hint
            hints = bfs_path(grid, rows, cols, mouse, end) if show_hint else None
            draw_maze(grid, rows, cols, mouse, end, moves,
                      trail=trail, hints=hints)
            continue

        if key == 'p':
            auto_solve(grid, rows, cols, mouse, end, trail)
            return True

        if key not in MOVE_KEYS:
            continue

        dr, dc = MOVE_KEYS[key]
        nr, nc = mouse[0] + dr, mouse[1] + dc

        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != 'X':
            trail.append(mouse)
            mouse  = (nr, nc)
            moves += 1

            if show_hint:
                hints = bfs_path(grid, rows, cols, mouse, end)

            if mouse == end:
                draw_maze(grid, rows, cols, mouse, end, moves, trail=trail)
                print(
                    f"  {paint('YOU WIN!', GREEN + BOLD)}  "
                    f"Reached the Cheese in "
                    f"{paint(str(moves), YELLOW + BOLD)} moves!"
                )
                print()
                input("  Press Enter to continue...")
                return True

        draw_maze(grid, rows, cols, mouse, end, moves,
                  trail=trail, hints=hints if show_hint else None)


def main():
    clear()
    print()
    print(paint("  ╔══════════════════════════════════════╗", CYAN))
    print(paint("  ║         M A Z E   G A M E            ║", CYAN + BOLD))
    print(paint("  ╚══════════════════════════════════════╝", CYAN))
    print()
    print(f"  {paint('M', YELLOW + BOLD)} = Mouse (you)      {paint('C', GREEN + BOLD)} = Cheese (goal)")
    print(f"  {paint('X', WHITE + DIM)} = Wall              {'O'} = Open path")
    print(f"  {paint('*', CYAN)} = Hint path        {paint('.', DIM)} = Your trail")
    print()
    print(f"  Maze size sets the number of {paint('rooms', WHITE + BOLD)} in each direction.")
    print(f"  (A size-5 maze generates an 11×11 grid.)")
    print()

    while True:
        try:
            raw = input("  Enter maze size (3–25): ").strip()
            n = int(raw)
            if 3 <= n <= 25:
                break
            print("  Please enter a value between 3 and 25.")
        except ValueError:
            print("  Please enter a valid number.")
        except (KeyboardInterrupt, EOFError):
            print("\n  Bye!")
            sys.exit(0)

    while True:
        result = play_game(n)
        if not result:
            break
        try:
            again = input("  Play again? (y/n): ").strip().lower()
            if again != 'y':
                break
        except (KeyboardInterrupt, EOFError):
            break

    clear()
    print("  Thanks for playing!\n")


if __name__ == '__main__':
    main()
