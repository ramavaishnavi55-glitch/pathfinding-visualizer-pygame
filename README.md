# Pathfinding Visualizer - BFS vs DFS

An interactive 25 x 25 grid that animates Breadth-First Search (BFS) and
Depth-First Search (DFS) on the same maze. Compare traversal order, path length,
nodes visited, execution time, and the queue-versus-stack tradeoff.

## Features

- Dark, high-contrast Pygame interface at 1200 x 750 and 60 FPS.
- Draw and erase walls; drag the start and goal markers.
- Animated BFS, DFS, and sequential comparison mode with adjustable speed.
- Per-run metrics and a nodes-visited comparison bar chart.
- Random maze generation at approximately 28% wall density, with a carved
  Manhattan corridor so the generated board always has a solution.
- Clear Path preserves walls; Clear Walls preserves the markers; Reset Board
  restores the empty default board.
- Input is ignored while an animation is running, while window-close events
  remain responsive.

## Screenshots

Add a screenshot after running the project:

![Pathfinding Visualizer screenshot](screenshots/pathfinding-visualizer.png)

## Install and run

Requires Python 3.9 or newer.

```bash
cd pathfinding-visualizer-pygame
python -m pip install -r requirements.txt
python main.py
```

Or install the sole third-party dependency directly with
`python -m pip install pygame`.

## Controls

| Input | Action |
|---|---|
| Left click or drag | Draw walls |
| Right click or drag | Erase walls |
| Drag S or G | Move Start or Goal |
| Space | Visualize BFS |
| D | Visualize DFS |
| C | Clear visited cells and path |
| M | Generate a random maze |

The sidebar also has buttons for all actions and a speed slider. Start and Goal
cannot be placed on walls or on top of each other.

## BFS vs DFS

| Property | BFS | DFS |
|---|---|---|
| Data structure | FIFO queue (`collections.deque`) | LIFO stack (`list`) |
| Exploration | Level by level, by distance from Start | Follows a branch deeply, then backtracks |
| Shortest path | Yes, for an unweighted grid | Not guaranteed |
| Typical result | Minimum number of moves | A valid route, which may be longer |
| Time complexity | O(V + E) | O(V + E) |
| Space complexity | O(V) | O(V) |

Here V is the number of traversable cells and E is the number of valid
neighbor-to-neighbor connections. For this four-directional grid, E is at most
about 4V. Both algorithms use a `visited` set so each cell is processed once,
and a `parent` dictionary to reconstruct the route by backtracking from Goal.

The DFS implementation uses an explicit stack instead of Python recursion. It
has the same depth-first behavior, avoids recursion-depth limits, and pushes
neighbors in reverse order so exploration occurs Up, Right, Down, Left.

## Project structure

```text
pathfinding-visualizer-pygame/
├── main.py
├── algorithms.py
├── grid.py
├── ui.py
├── requirements.txt
└── README.md
```

## Resume bullets

- Built an interactive Python/Pygame pathfinding visualizer to compare BFS and
  DFS traversal, shortest paths, and node expansion on editable 2D mazes.
- Implemented queue-based BFS and iterative stack-based DFS with visited sets,
  parent maps, and route reconstruction in O(V + E) time.
- Designed a 60-FPS event-driven animation system with adjustable traversal
  speed, draggable endpoints, wall editing, and responsive input handling.
- Added randomized solvable maze generation and live analytics for visited
  nodes, path length, runtime, and BFS-versus-DFS comparison.

## Upload to GitHub

1. Create a new empty repository on GitHub (for example,
   `pathfinding-visualizer-pygame`).
2. From this project directory, initialize and push the source:

   ```bash
   git init
   git add main.py algorithms.py grid.py ui.py requirements.txt README.md
   git commit -m "Build Pygame BFS vs DFS pathfinding visualizer"
   git branch -M main
   git remote add origin https://github.com/<your-username>/pathfinding-visualizer-pygame.git
   git push -u origin main
   ```
3. Replace `<your-username>` with your GitHub username. Add a real screenshot
   under `screenshots/` and update the screenshot path in this README.

## PyInstaller college-demo build

PyInstaller is a packaging tool and is intentionally not a runtime dependency
of this project. In a separate build environment, install it and create a
single-folder Windows executable:

```bash
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --name PathfindingVisualizer main.py
```

The runnable folder is `dist/PathfindingVisualizer/`; copy that folder to the
demo machine. To create one executable file instead, use `--onefile` instead
of relying on the single-folder output:

```bash
pyinstaller --noconfirm --clean --windowed --onefile --name PathfindingVisualizer main.py
```

Build the executable on the same operating system and architecture as the
target machine. Pygame and its assets (this project has no external assets) are
bundled by PyInstaller.

## Viva questions and short answers

1. **What does BFS use to manage its frontier?** A FIFO queue; cells discovered
   first are explored first.
2. **Why does BFS find a shortest path here?** Every move has equal cost, and
   BFS explores in increasing distance layers.
3. **What data structure does DFS use?** A LIFO stack, so the latest discovered
   neighbor is explored first.
4. **Does DFS always find the shortest path?** No. It finds a route if one
   exists, but its route can be longer than BFS's.
5. **What is the purpose of the visited set?** It prevents repeated processing
   and cycles, ensuring each cell enters the frontier at most once.
6. **Why store a parent for each discovered cell?** Parent links let the
   program reconstruct the route backward from Goal to Start.
7. **What is the complexity of BFS and DFS?** Both are O(V + E) time and O(V)
   space when using adjacency lists.
8. **How is the search animation kept responsive?** Algorithms return ordered
   results immediately; the Pygame main loop reveals cells over frames without
   blocking sleeps.
9. **How does random maze generation ensure a route exists?** It scatters
   walls, then clears a direct Manhattan corridor between the endpoints.
10. **Why is DFS implemented iteratively?** An explicit stack avoids Python
    recursion-limit issues while preserving depth-first traversal.

## Future scope

Add weighted terrain and Dijkstra's algorithm, then add A* with configurable
heuristics. Other extensions include diagonal movement, maze-generation
algorithms, and saving/loading board layouts.
