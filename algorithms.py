"""Grid-search algorithms used by the visualizer.

Coordinates are (row, column) pairs. The search functions do no drawing or
waiting; they return data for the main loop to animate.
"""

from collections import deque
from time import perf_counter


NEIGHBOR_OFFSETS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def _search_result(started_at, visited_order, final_path):
    elapsed_ms = (perf_counter() - started_at) * 1000
    return {
        "visited_order": visited_order,
        "final_path": final_path,
        "nodes_visited": len(visited_order),
        "path_length": max(0, len(final_path) - 1),
        "time_taken": elapsed_ms,
    }


def _reconstruct_path(parent, start, goal):
    """Follow parent links backwards from the goal, then reverse the route."""
    if goal not in parent:
        return []

    path = []
    current = goal
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()
    return path if path and path[0] == start else []


def breadth_first_search(grid, start, goal):
    """Return a shortest path using BFS and a FIFO queue.

    A node is marked visited when it is enqueued, so it can enter the queue
    only once. FIFO order explores every distance layer before the next one;
    therefore, the first route found to the goal has the fewest edges.
    """
    started_at = perf_counter()
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if not rows or not cols or not _is_open(grid, start, rows, cols) or not _is_open(
        grid, goal, rows, cols
    ):
        return _search_result(started_at, [], [])

    queue = deque([start])
    visited = {start}
    parent = {start: None}
    visited_order = []

    while queue:
        current = queue.popleft()
        visited_order.append(current)
        if current == goal:
            break

        for neighbor in _neighbors(current, rows, cols):
            if neighbor in visited or grid[neighbor[0]][neighbor[1]].is_wall:
                continue
            visited.add(neighbor)
            parent[neighbor] = current
            queue.append(neighbor)

    final_path = _reconstruct_path(parent, start, goal)
    return _search_result(started_at, visited_order, final_path)


def depth_first_search(grid, start, goal):
    """Return a path using an explicit LIFO stack (iterative DFS).

    Recursive DFS would visit a node, recursively call itself for each
    unvisited neighbor, and backtrack when that branch has no new neighbors.
    This explicit stack expresses the same depth-first idea without risking
    Python's recursion limit. Neighbors are pushed in reverse order so they
    are popped and explored Up, Right, Down, Left.
    """
    started_at = perf_counter()
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if not rows or not cols or not _is_open(grid, start, rows, cols) or not _is_open(
        grid, goal, rows, cols
    ):
        return _search_result(started_at, [], [])

    # Each stack frame stores a node, its ordered neighbors, and the next
    # neighbor index. This mirrors recursive DFS while keeping control on the
    # heap instead of Python's call stack.
    stack = [(start, _neighbors(start, rows, cols), 0)]
    visited = {start}
    parent = {start: None}
    visited_order = [start]
    if start == goal:
        return _search_result(started_at, visited_order, [start])

    while stack:
        current, neighbors, next_index = stack[-1]
        if next_index == len(neighbors):
            stack.pop()
            continue

        neighbor = neighbors[next_index]
        stack[-1] = (current, neighbors, next_index + 1)
        if neighbor in visited or grid[neighbor[0]][neighbor[1]].is_wall:
            continue

        visited.add(neighbor)
        parent[neighbor] = current
        visited_order.append(neighbor)
        if neighbor == goal:
            break
        stack.append((neighbor, _neighbors(neighbor, rows, cols), 0))

    final_path = _reconstruct_path(parent, start, goal)
    return _search_result(started_at, visited_order, final_path)


def _is_open(grid, position, rows, cols):
    row, col = position
    return 0 <= row < rows and 0 <= col < cols and not grid[row][col].is_wall


def _neighbors(position, rows, cols):
    row, col = position
    result = []
    for row_delta, col_delta in NEIGHBOR_OFFSETS:
        neighbor = (row + row_delta, col + col_delta)
        if 0 <= neighbor[0] < rows and 0 <= neighbor[1] < cols:
            result.append(neighbor)
    return result
