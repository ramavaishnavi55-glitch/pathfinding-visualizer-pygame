"""Entry point for Pathfinding Visualizer - BFS vs DFS."""

import pygame

from algorithms import breadth_first_search, depth_first_search
from grid import COLORS, Grid
from ui import Sidebar


WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 750
FPS = 60


class PathfindingVisualizer:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pathfinding Visualizer - BFS vs DFS")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont("arial", 18, bold=True)
        self.body_font = pygame.font.SysFont("arial", 12)
        self.label_font = pygame.font.SysFont("arial", 13, bold=True)
        self.grid = Grid()
        self.sidebar = Sidebar()
        self.speed = 0.55
        self.results = {}
        self.compare_mode = False
        self.animation = None
        self.drag_marker = None
        self.status_message = ""
        self.status_until = 0

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            running = self._handle_events()
            self._advance_animation()
            self._draw()
        pygame.quit()

    def _handle_events(self):
        disabled = self.animation is not None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            action, speed = self.sidebar.handle_event(event, disabled)
            if speed is not None:
                self.speed = speed
            if action is not None:
                self._run_action(action)

            if disabled:
                continue
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self._start_search("BFS")
                elif event.key == pygame.K_d:
                    self._start_search("DFS")
                elif event.key == pygame.K_c:
                    self._run_action("clear_path")
                elif event.key == pygame.K_m:
                    self._run_action("maze")
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button in (1, 3):
                    self._edit_board(event.pos, event.button)
            elif event.type == pygame.MOUSEMOTION:
                if self.drag_marker:
                    position = self.grid.position_from_pixel(event.pos)
                    if position is not None:
                        self.grid.move_marker(self.drag_marker, position)
                elif event.buttons[0] or event.buttons[2]:
                    button = 1 if event.buttons[0] else 3
                    self._edit_board(event.pos, button)
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.drag_marker = None
        return True

    def _edit_board(self, pixel_position, button):
        position = self.grid.position_from_pixel(pixel_position)
        if position is None:
            return
        cell = self.grid.cell_at(position)
        if button == 1 and (cell.is_start or cell.is_goal):
            self.drag_marker = "start" if cell.is_start else "goal"
            self.grid.clear_path()
            self._clear_results()
        elif button == 1:
            if self.grid.set_wall(position, True):
                self.grid.clear_path()
                self._clear_results()
        elif button == 3:
            if self.grid.set_wall(position, False):
                self.grid.clear_path()
                self._clear_results()

    def _run_action(self, action):
        if action in ("bfs", "dfs"):
            self._start_search(action.upper())
        elif action == "compare":
            self._start_compare()
        elif action == "maze":
            self.grid.generate_random_maze()
            self._clear_results()
        elif action == "clear_path":
            self.grid.clear_path()
            self._clear_results()
        elif action == "clear_walls":
            self.grid.clear_walls()
            self._clear_results()
        elif action == "reset":
            self.grid.reset_board()
            self._clear_results()

    def _start_search(self, name):
        self.grid.clear_path()
        result = self._search(name)
        self.results = {name: result}
        self.compare_mode = False
        self._begin_animation(name, result, next_mode=None)

    def _start_compare(self):
        self.grid.clear_path()
        bfs_result = self._search("BFS")
        dfs_result = self._search("DFS")
        self.results = {"BFS": bfs_result, "DFS": dfs_result}
        self.compare_mode = True
        self._begin_animation("BFS", bfs_result, next_mode=("DFS", dfs_result))

    def _search(self, name):
        search = breadth_first_search if name == "BFS" else depth_first_search
        return search(self.grid.cells, self.grid.start_pos, self.grid.goal_pos)

    def _begin_animation(self, name, result, next_mode):
        self.animation = {
            "name": name,
            "result": result,
            "next_mode": next_mode,
            "phase": "visited",
            "visited_index": 0,
            "path_index": 0,
            "last_tick": pygame.time.get_ticks(),
        }
        self.status_message = ""

    def _advance_animation(self):
        if self.animation is None:
            return
        now = pygame.time.get_ticks()
        interval = int(55 - self.speed * 48)
        state = self.animation
        while now - state["last_tick"] >= interval and self.animation is state:
            state["last_tick"] += interval
            result = state["result"]
            if state["phase"] == "visited":
                order = result["visited_order"]
                if state["visited_index"] < len(order):
                    position = order[state["visited_index"]]
                    cell = self.grid.cell_at(position)
                    if not (cell.is_start or cell.is_goal):
                        cell.visit_type = state["name"]
                    state["visited_index"] += 1
                else:
                    state["phase"] = "path"
            elif state["path_index"] < len(result["final_path"]):
                position = result["final_path"][state["path_index"]]
                cell = self.grid.cell_at(position)
                if not (cell.is_start or cell.is_goal):
                    cell.is_path = True
                state["path_index"] += 1
            else:
                next_mode = state["next_mode"]
                if next_mode is not None:
                    self.grid.clear_path()
                    self._begin_animation(next_mode[0], next_mode[1], next_mode=None)
                else:
                    self.animation = None
                    if not result["final_path"]:
                        self._set_status("No Path Found! Remove some walls.")

    def _set_status(self, message):
        self.status_message = message
        self.status_until = pygame.time.get_ticks() + 5000

    def _clear_results(self):
        self.results = {}
        self.compare_mode = False
        self.status_message = ""

    def _draw(self):
        self.screen.fill(COLORS["background"])
        mouse_position = pygame.mouse.get_pos()
        active_status = (
            self.status_message if pygame.time.get_ticks() < self.status_until else ""
        )
        self.sidebar.draw(
            self.screen,
            mouse_position,
            self.speed,
            self.results,
            self.compare_mode,
            self.animation is not None,
            active_status,
        )
        self.screen.blit(
            self.title_font.render("SEARCH SPACE", True, COLORS["text"]),
            (425, 19),
        )
        self.screen.blit(
            self.body_font.render("25 x 25 GRID   /   4-DIRECTIONAL MOVEMENT", True, COLORS["muted"]),
            (570, 24),
        )
        self.grid.draw(self.screen, self.label_font)

        if active_status:
            banner = pygame.Rect(425, 722, 650, 22)
            pygame.draw.rect(self.screen, (67, 25, 37), banner, border_radius=7)
            text = self.body_font.render(active_status, True, COLORS["danger"])
            self.screen.blit(text, text.get_rect(center=banner.center))
        else:
            footer = self.body_font.render(
                "Explore the same maze with two different search strategies.",
                True,
                COLORS["muted"],
            )
            self.screen.blit(footer, (425, 725))
        pygame.display.flip()


def main():
    PathfindingVisualizer().run()


if __name__ == "__main__":
    main()
