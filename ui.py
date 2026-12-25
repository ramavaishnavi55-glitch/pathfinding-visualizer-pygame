"""Pygame controls and sidebar rendering."""

import pygame

from grid import COLORS


class Button:
    def __init__(self, label, action, rect, font, accent=False):
        self.label = label
        self.action = action
        self.rect = pygame.Rect(rect)
        self.font = font
        self.accent = accent

    def draw(self, surface, mouse_position, disabled=False):
        hovered = self.rect.collidepoint(mouse_position) and not disabled
        if disabled:
            fill = (35, 42, 55)
            text_color = (109, 120, 139)
        elif self.accent:
            fill = (46, 105, 176) if hovered else (37, 82, 138)
            text_color = COLORS["text"]
        else:
            fill = (49, 62, 83) if hovered else (34, 44, 61)
            text_color = COLORS["text"]
        pygame.draw.rect(surface, fill, self.rect, border_radius=8)
        if hovered:
            pygame.draw.rect(surface, (98, 167, 255), self.rect, 1, border_radius=8)
        label = self.font.render(self.label, True, text_color)
        surface.blit(label, label.get_rect(center=self.rect.center))

    def clicked(self, position):
        return self.rect.collidepoint(position)


class Sidebar:
    WIDTH = 300

    def __init__(self):
        self.font = pygame.font.SysFont("arial", 13)
        self.small_font = pygame.font.SysFont("arial", 11)
        self.label_font = pygame.font.SysFont("arial", 12, bold=True)
        self.title_font = pygame.font.SysFont("arial", 23, bold=True)
        self.buttons = [
            Button("Visualize BFS", "bfs", (18, 243, 126, 32), self.font, True),
            Button("Visualize DFS", "dfs", (156, 243, 126, 32), self.font, True),
            Button("Compare Both", "compare", (18, 282, 264, 32), self.font),
            Button("Generate Random Maze", "maze", (18, 321, 264, 32), self.font),
            Button("Clear Path", "clear_path", (18, 360, 126, 32), self.font),
            Button("Clear Walls", "clear_walls", (156, 360, 126, 32), self.font),
            Button("Reset Board", "reset", (18, 399, 264, 32), self.font),
        ]
        self.slider_rect = pygame.Rect(28, 469, 238, 8)
        self.slider_dragging = False

    def handle_event(self, event, disabled=False):
        if disabled:
            return None, None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.clicked(event.pos):
                    return button.action, None
            if self.slider_rect.inflate(0, 22).collidepoint(event.pos):
                self.slider_dragging = True
                return None, self._slider_value(event.pos[0])
        elif event.type == pygame.MOUSEMOTION and self.slider_dragging:
            return None, self._slider_value(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP:
            self.slider_dragging = False
        return None, None

    def _slider_value(self, x):
        return max(0.0, min(1.0, (x - self.slider_rect.left) / self.slider_rect.width))

    def draw(self, surface, mouse_position, speed, results, compare, disabled, status):
        pygame.draw.rect(surface, COLORS["panel"], (0, 0, self.WIDTH, 750))
        pygame.draw.line(surface, COLORS["border"], (self.WIDTH - 1, 0), (self.WIDTH - 1, 750))

        surface.blit(self.title_font.render("PATHFINDER", True, COLORS["text"]), (18, 20))
        surface.blit(self.font.render("BFS vs DFS  /  SEARCH LAB", True, COLORS["accent"]), (20, 52))
        self._section(surface, "LEGEND", 88)
        legend = (
            ("Start", "start"),
            ("Goal", "goal"),
            ("Wall", "wall"),
            ("BFS visited", "bfs"),
            ("DFS visited", "dfs"),
            ("Final path", "path"),
        )
        for index, (label, color_key) in enumerate(legend):
            col = index % 2
            row = index // 2
            x = 20 + col * 138
            y = 110 + row * 22
            pygame.draw.rect(surface, COLORS[color_key], (x, y + 2, 12, 12), border_radius=3)
            surface.blit(self.small_font.render(label, True, COLORS["muted"]), (x + 19, y))

        self._section(surface, "CONTROLS", 180)
        for button in self.buttons:
            button.draw(surface, mouse_position, disabled)
        self._section(surface, "ANIMATION SPEED", 444)
        surface.blit(self.small_font.render("SLOW", True, COLORS["muted"]), (20, 463))
        surface.blit(self.small_font.render("FAST", True, COLORS["muted"]), (263, 463))
        pygame.draw.line(
            surface, COLORS["border"], self.slider_rect.midleft, self.slider_rect.midright, 4
        )
        knob_x = self.slider_rect.left + int(speed * self.slider_rect.width)
        pygame.draw.circle(surface, COLORS["accent"], (knob_x, self.slider_rect.centery), 8)
        pygame.draw.circle(surface, COLORS["text"], (knob_x, self.slider_rect.centery), 3)

        self._section(surface, "METRICS DASHBOARD", 490)
        if compare and "BFS" in results and "DFS" in results:
            self._draw_comparison(surface, results, status)
        elif results:
            name, result = next(reversed(results.items()))
            self._draw_single_result(surface, name, result, status)
        else:
            surface.blit(self.small_font.render("Run a search to see its results.", True, COLORS["muted"]), (20, 514))

        pygame.draw.line(surface, COLORS["border"], (18, 690), (282, 690))
        self._section(surface, "QUICK KEYS", 696)
        instructions = (
            "Left-drag: draw wall    Right-drag: erase",
            "Drag S / G to move markers",
            "SPACE: BFS    D: DFS    C: Clear    M: Maze",
        )
        for index, instruction in enumerate(instructions):
            surface.blit(
                self.small_font.render(instruction, True, COLORS["muted"]),
                (20, 716 + index * 12),
            )

    def _section(self, surface, text, y):
        surface.blit(self.label_font.render(text, True, COLORS["muted"]), (20, y))

    def _draw_single_result(self, surface, name, result, status):
        self._metric_line(surface, 514, f"{name}  |  {self._structure(name)}", COLORS[name.lower()])
        self._metric_line(surface, 535, f"Nodes visited  {result['nodes_visited']}")
        self._metric_line(surface, 553, f"Path length  {result['path_length']} edges")
        self._metric_line(surface, 571, f"Time  {result['time_taken']:.3f} ms")
        self._metric_line(
            surface,
            589,
            f"Shortest?  {'Yes' if name == 'BFS' and result['final_path'] else 'Not guaranteed' if result['final_path'] else 'No path'}",
        )
        if not result["final_path"] and status:
            self._metric_line(surface, 610, status, COLORS["danger"])

    def _draw_comparison(self, surface, results, status):
        bfs = results["BFS"]
        dfs = results["DFS"]
        self._metric_line(surface, 514, "ALGORITHM / DS      NODES  PATH   TIME", COLORS["muted"])
        self._metric_line(
            surface,
            531,
            f"BFS / Queue      {bfs['nodes_visited']:>3}    {bfs['path_length']:>3}   {bfs['time_taken']:.2f}ms",
            COLORS["bfs"],
        )
        self._metric_line(
            surface,
            548,
            f"DFS / Stack      {dfs['nodes_visited']:>3}    {dfs['path_length']:>3}   {dfs['time_taken']:.2f}ms",
            COLORS["dfs"],
        )
        path_winner = (
            self._winner(bfs, dfs, "path_length")
            if bfs["final_path"] and dfs["final_path"]
            else "No route"
        )
        node_winner = self._winner(bfs, dfs, "nodes_visited")
        self._metric_line(surface, 566, f"Shortest path winner: {path_winner}", COLORS["path"])
        self._metric_line(surface, 582, f"Fewer visited winner: {node_winner}", COLORS["accent"])
        self._metric_line(surface, 599, "NODES VISITED", COLORS["muted"])
        self._draw_bar(surface, 612, "BFS", bfs["nodes_visited"], dfs["nodes_visited"], COLORS["bfs"])
        self._draw_bar(surface, 624, "DFS", dfs["nodes_visited"], bfs["nodes_visited"], COLORS["dfs"])
        self._metric_line(surface, 638, "PATH LENGTH", COLORS["muted"])
        self._draw_bar(surface, 650, "BFS", bfs["path_length"], dfs["path_length"], COLORS["bfs"])
        self._draw_bar(surface, 662, "DFS", dfs["path_length"], bfs["path_length"], COLORS["dfs"])
        if not bfs["final_path"] or not dfs["final_path"]:
            if status:
                self._metric_line(surface, 678, status, COLORS["danger"])

    def _draw_bar(self, surface, y, label, value, other, color):
        surface.blit(self.small_font.render(label, True, COLORS["muted"]), (22, y - 2))
        x, width = 59, 202
        max_value = max(1, value, other)
        bar_width = max(2, int(width * value / max_value))
        pygame.draw.rect(surface, COLORS["panel_light"], (x, y, width, 8), border_radius=4)
        pygame.draw.rect(surface, color, (x, y, bar_width, 8), border_radius=4)
        surface.blit(self.small_font.render(str(value), True, COLORS["text"]), (267, y - 3))

    def _metric_line(self, surface, y, text, color=None):
        color = color or COLORS["text"]
        surface.blit(self.small_font.render(text, True, color), (20, y))

    @staticmethod
    def _structure(name):
        return "Queue" if name == "BFS" else "Stack"

    @staticmethod
    def _winner(bfs, dfs, key):
        left, right = bfs[key], dfs[key]
        if left == right:
            return "Tie"
        return "BFS" if left < right else "DFS"
