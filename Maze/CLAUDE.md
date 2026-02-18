# Maze Game - Claude Code Guide

## Project Overview

A terminal-based maze game written in Python 3. The player navigates a mouse (M) through a procedurally generated maze to reach cheese (C). The entire project lives in a single file: `maze.py`.

## Running the Game

```bash
python3 maze.py
```

No dependencies to install - uses only the Python standard library.

## Architecture

`maze.py` is the sole source file (~314 lines). Key sections:

| Function | Lines | Purpose |
|---|---|---|
| `paint()` | 34–38 | Wrap text in ANSI color codes |
| `clear()` | 41–42 | Clear terminal screen |
| `getch()` | 45–73 | Read single keypress (Unix + Windows) |
| `generate_maze(n)` | 76–105 | DFS backtracking maze generation |
| `bfs_path()` | 108–123 | BFS shortest-path for hints/auto-solve |
| `draw_maze()` | 126–173 | Render maze to terminal |
| `auto_solve()` | 176–203 | Animated BFS solution playback |
| `play_game()` | 206–266 | Main game loop |
| `main()` | 269–310 | Entry point, size prompt, replay loop |

## Maze Representation

- Grid size: `(2n+1) × (2n+1)` for a maze of size `n` (valid range: 3–25)
- Rooms are at odd indices; walls are at even indices
- Generation uses iterative DFS to guarantee a perfect maze (exactly one path between any two rooms)

## Controls

| Key | Action |
|---|---|
| W / ↑ | Move up |
| S / ↓ | Move down |
| A / ← | Move left |
| D / → | Move right |
| H | Toggle hint path |
| P | Auto-solve (animated) |
| Q / Esc | Quit |

## Platform Notes

- Terminal input uses `tty`/`termios` on Unix/macOS and `msvcrt` on Windows
- ANSI color codes are only emitted when stdout is a TTY
- Screen clearing uses `clear` on Unix and `cls` on Windows

## Testing

There is no automated test suite. Test by running the game interactively:

```bash
python3 maze.py
```

Verify:
1. Maze generates correctly for sizes 3–25
2. WASD and arrow keys move the player
3. H toggles the hint overlay
4. P animates the solution
5. Reaching the cheese triggers the win prompt
6. Q/Esc exits cleanly

## Common Tasks

**Add a new display color:**
Add an entry to the color dict inside `paint()` and reference it by name at call sites.

**Change animation speed:**
Adjust the `time.sleep(0.15)` delay in `auto_solve()`.

**Extend maze size limits:**
Update the input validation range in `main()` (currently `3 <= n <= 25`).

**Add a new keybinding:**
Handle the new key character inside the `while True` loop in `play_game()`.
