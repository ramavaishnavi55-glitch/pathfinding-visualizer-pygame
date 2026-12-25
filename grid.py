"""Cell and board model for the Pygame pathfinding visualizer."""

import random

import pygame


COLORS = {
    "background": (12, 16, 25),
    "panel": (18, 24, 36),
    "panel_light": (25, 33, 48),
    "border": (43, 53, 71),
    "empty": (28, 37, 53),
    "empty_hover": (37, 48, 67),
    "wall": (7, 10, 16),
    "start": (49, 213, 139),
    "goal": (255, 91, 105),
    "bfs": (54, 153, 255),
    "dfs": (169, 105, 255),
    "path": (255, 208, 74),
    "text": (235, 241, 250),
    "muted": (147, 161, 181),
    "accent": (92, 163, 255),
    "danger": (255, 91, 105),
}


class Cell:
    """One square on the board, including its logical and visual state."""

    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.is_wall = False
        self.is_start = False
        self.is_goal = False
        self.visit_type = None
        self.is_path = False
        self.color = COLORS["empty"]

    def update_color(self):
        if self.is_start:
            self.color = COLORS["start"]
        elif self.is_goal:
            self.color = COLORS["goal"]
        elif self.is_wall:
            self.color = COLORS["wall"]
        elif self.is_path:
            self.color = COLORS["path"]
        elif self.visit_type == "BFS":
            self.color = COLORS["bfs"]
        elif self.visit_type == "DFS":
            self.color = COLORS["dfs"]
        else:
            self.color = COLORS["empty"]

    def draw(self, surface, rect, label_font):
        self.update_color()
        pygame.draw.rect(surface, self.color, rect, border_radius=4)
        pygame.draw.rect(surface, COLORS["border"], rect, width=1, border_radius=4)
        if self.is_start or self.is_goal:
            label = label_font.render("S" if self.is_start else "G", True, (10, 18, 27))
            surface.blit(label, label.get_rect(center=rect.center))


class Grid:
    """25x25 board and all operations that preserve its invariants."""

    def __init__(self, rows=25, cols=25, cell_size=26, x=425, y=64):
        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size
        self.x = x
        self.y = y
        self.start_pos = (rows // 2, 4)
        self.goal_pos = (rows // 2, cols - 5)
        self.cells = []
        self.reset_board()

    def reset_board(self):
        self.cells = [[Cell(row, col) for col in range(self.cols)] for row in range(self.rows)]
        self.start_pos = (self.rows // 2, 4)
        self.goal_pos = (self.rows // 2, self.cols - 5)
        self.cell_at(self.start_pos).is_start = True
        self.cell_at(self.goal_pos).is_goal = True

    def cell_at(self, position):
        row, col = position
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.cells[row][col]
        return None

    def position_from_pixel(self, position):
        px, py = position
        col = (px - self.x) // self.cell_size
        row = (py - self.y) // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return int(row), int(col)
        return None

    def set_wall(self, position, is_wall=True):
        cell = self.cell_at(position)
        if cell is None or cell.is_start or cell.is_goal:
            return False
        cell.is_wall = is_wall
        if is_wall:
            cell.visit_type = None
            cell.is_path = False
        cell.update_color()
        return True

    def move_marker(self, marker, position):
        cell = self.cell_at(position)
        other_position = self.goal_pos if marker == "start" else self.start_pos
        if (
            cell is None
            or cell.is_wall
            or position == other_position
            or marker not in ("start", "goal")
        ):
            return False

        old_position = self.start_pos if marker == "start" else self.goal_pos
        old_cell = self.cell_at(old_position)
        old_cell.is_start = False
        old_cell.is_goal = False
        if marker == "start":
            self.start_pos = position
            cell.is_start = True
        else:
            self.goal_pos = position
            cell.is_goal = True
        old_cell.update_color()
        cell.update_color()
        return True

    def clear_path(self):
        for row in self.cells:
            for cell in row:
                cell.visit_type = None
                cell.is_path = False
                cell.update_color()

    def clear_walls(self):
        for row in self.cells:
            for cell in row:
                cell.is_wall = False
        self.clear_path()

    def generate_random_maze(self, wall_probability=0.28):
        """Scatter walls, then carve a Manhattan corridor to guarantee a route."""
        self.clear_path()
        for row in self.cells:
            for cell in row:
                cell.is_wall = (
                    (cell.row, cell.col) not in (self.start_pos, self.goal_pos)
                    and random.random() < wall_probability
                )

        # Clear one direct corridor. This makes the random board solvable while
        # keeping the remaining walls varied and close to the requested density.
        row, col = self.start_pos
        goal_row, goal_col = self.goal_pos
        while col != goal_col:
            self.cells[row][col].is_wall = False
            col += 1 if goal_col > col else -1
        while row != goal_row:
            self.cells[row][col].is_wall = False
            row += 1 if goal_row > row else -1
        self.cells[goal_row][goal_col].is_wall = False
        for line in self.cells:
            for cell in line:
                cell.update_color()

    def draw(self, surface, label_font):
        board_rect = pygame.Rect(
            self.x - 8,
            self.y - 8,
            self.cols * self.cell_size + 16,
            self.rows * self.cell_size + 16,
        )
        pygame.draw.rect(surface, COLORS["panel"], board_rect, border_radius=14)
        for row in self.cells:
            for cell in row:
                rect = pygame.Rect(
                    self.x + cell.col * self.cell_size + 1,
                    self.y + cell.row * self.cell_size + 1,
                    self.cell_size - 2,
                    self.cell_size - 2,
                )
                cell.draw(surface, rect, label_font)
