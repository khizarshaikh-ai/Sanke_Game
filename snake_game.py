import pygame
import random
import sys

# Initialize Pygame and its sub-modules
pygame.init()
pygame.font.init()

# --- CONSTANTS & CONFIGURATION ---
SCREEN_WIDTH = 950
SCREEN_HEIGHT = 700
SIDEBAR_WIDTH = 250

# Default custom color theme palette
HEX_PINK = (255, 0, 82)  # #FF0052
HEX_YELLOW = (255, 212, 0)  # #FFD400
HEX_GREEN = (0, 198, 141)  # #00C68D
HEX_BLUE = (0, 85, 218)  # #0055DA

# UI Theme Colors
COLOR_BG = (12, 14, 20)
COLOR_SIDEBAR = (22, 26, 36)
COLOR_TEXT = (240, 240, 245)
COLOR_MUTED = (140, 145, 160)
COLOR_GRID = (25, 30, 45)

SKIN_COLORS = [HEX_PINK, HEX_YELLOW, HEX_GREEN, HEX_BLUE]
SKIN_NAMES = ["Cyber Pink", "Volt Yellow", "Matrix Green", "Neon Blue"]

# Directional Vectors
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


class GameState:
    """Holds all state variables and ensures strict collision accuracy."""

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("Futuristic Neon Serpent")
        self.clock = pygame.time.Clock()
        self.current_state = "MENU"

        self.grid_size = 25
        self.grid_width = 0
        self.grid_height = 0

        self.p1_skin_idx = 0
        self.p2_skin_idx = 1
        self.is_multiplayer = False

        self.snake1 = []
        self.dir1 = RIGHT
        self.next_dir1 = RIGHT
        self.score1 = 0
        self.alive1 = True

        self.snake2 = []
        self.dir2 = RIGHT
        self.next_dir2 = RIGHT
        self.score2 = 0
        self.alive2 = True

        self.obstacles = []
        self.food_pos = (0, 0)
        self.powerup_pos = None
        self.powerup_timer = 0
        self.ghost_mode_active = False
        self.game_speed = 10

        self.high_score = 0
        self.ai_advice = "SYSTEM LOCK: Choose settings and deploy matrix."

        self.font_title = pygame.font.SysFont("Arial", 32, bold=True)
        self.font_body = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 14)

        self.recalculate_grid_dimensions()
        self.reset_game_data()

    def recalculate_grid_dimensions(self):
        """Dynamic grid bounds adjustments based on the active screen window size."""
        w, h = self.screen.get_size()
        self.grid_width = (w - SIDEBAR_WIDTH) // self.grid_size
        self.grid_height = h // self.grid_size

    def reset_game_data(self):
        """Safely positions snakes based on current grid size to avoid instant spawning deaths."""
        self.recalculate_grid_dimensions()

        # Player 1: Spawns in upper half facing RIGHT
        mid_y1 = max(2, self.grid_height // 3)
        self.snake1 = [(5, mid_y1), (4, mid_y1), (3, mid_y1)]
        self.dir1 = RIGHT
        self.next_dir1 = RIGHT
        self.score1 = 0
        self.alive1 = True

        # Player 2: Spawns in lower half facing RIGHT
        mid_y2 = max(2, (self.grid_height * 2) // 3)
        self.snake2 = [(5, mid_y2), (4, mid_y2), (3, mid_y2)]
        self.dir2 = RIGHT
        self.next_dir2 = RIGHT
        self.score2 = 0
        self.alive2 = True

        # Safe placement of static obstacle hazards
        self.obstacles = [
            (self.grid_width // 2, self.grid_height // 4),
            (self.grid_width // 2, (self.grid_height // 4) + 1),
            (self.grid_width // 2, (self.grid_height * 3) // 4),
            (self.grid_width // 2, ((self.grid_height * 3) // 4) + 1)
        ]

        self.powerup_timer = 0
        self.ghost_mode_active = False
        self.game_speed = 10
        self.powerup_pos = None
        self.spawn_food()

    def spawn_food(self):
        while True:
            x = random.randint(0, self.grid_width - 1)
            y = random.randint(0, self.grid_height - 1)
            pos = (x, y)
            # Ensure food never spawns inside snakes or obstacles
            if pos not in self.snake1 and pos not in self.snake2 and pos not in self.obstacles:
                self.food_pos = pos
                break

    def spawn_powerup(self):
        if random.random() < 0.25:
            while True:
                x = random.randint(0, self.grid_width - 1)
                y = random.randint(0, self.grid_height - 1)
                pos = (x, y)
                if pos not in self.snake1 and pos not in self.snake2 and pos not in self.obstacles and pos != self.food_pos:
                    self.powerup_pos = pos
                    break
        else:
            self.powerup_pos = None


# --- AI ADVICE ENGINE ---
def run_ai_coach_analysis(state):
    if not state.alive1 and state.is_multiplayer:
        state.ai_advice = "COACH: Player 1 Down! Player 2 must carry the payload!"
        return

    head = state.snake1[0]
    fx, fy = state.food_pos
    front_pos = (head[0] + state.dir1[0], head[1] + state.dir1[1])

    if (front_pos in state.snake1 or front_pos in state.obstacles or
            front_pos[0] < 0 or front_pos[0] >= state.grid_width or
            front_pos[1] < 0 or front_pos[1] >= state.grid_height):
        state.ai_advice = "CRITICAL: Evasive maneuvers required immediately!"
    else:
        if head[0] < fx:
            state.ai_advice = "COACH: Food is to your East. Clear path ahead."
        elif head[0] > fx:
            state.ai_advice = "COACH: Food source detected West. Adjust trajectory."
        else:
            state.ai_advice = "COACH: Alignment matched on grid axis. Push forward."


# --- RENDERING ENGINE ---
def draw_snake_preview(screen, x, y, color_rgb, font_obj, label):
    text = font_obj.render(label, True, COLOR_TEXT)
    screen.blit(text, (x, y - 25))
    for i in range(3):
        block_rect = pygame.Rect(x + (2 - i) * 20, y, 18, 18)
        pygame.draw.rect(screen, color_rgb, block_rect, border_radius=3)
        if i == 0:
            pygame.draw.rect(screen, COLOR_BG, (x + 12, y + 4, 3, 3))


def draw_sidebar_dashboard(state):
    w, h = state.screen.get_size()
    sidebar_x = w - SIDEBAR_WIDTH

    pygame.draw.rect(state.screen, COLOR_SIDEBAR, (sidebar_x, 0, SIDEBAR_WIDTH, h))
    pygame.draw.line(state.screen, HEX_BLUE, (sidebar_x, 0), (sidebar_x, h), 2)

    state.screen.blit(state.font_body.render("PLAYER 1 SCORE", True, COLOR_MUTED), (sidebar_x + 20, 30))
    state.screen.blit(state.font_title.render(str(state.score1), True, SKIN_COLORS[state.p1_skin_idx]),
                      (sidebar_x + 20, 55))

    if state.is_multiplayer:
        state.screen.blit(state.font_body.render("PLAYER 2 SCORE", True, COLOR_MUTED), (sidebar_x + 20, 120))
        state.screen.blit(state.font_title.render(str(state.score2), True, SKIN_COLORS[state.p2_skin_idx]),
                          (sidebar_x + 20, 145))

    state.screen.blit(state.font_body.render("HIGH RECORD", True, COLOR_MUTED), (sidebar_x + 20, 230))
    state.screen.blit(state.font_body.render(str(state.high_score), True, COLOR_TEXT), (sidebar_x + 20, 255))

    if state.ghost_mode_active:
        state.screen.blit(state.font_small.render(f"GHOST MODE: ON ({state.powerup_timer})", True, HEX_YELLOW),
                          (sidebar_x + 20, 310))

    ai_box_y = h - 220
    pygame.draw.rect(state.screen, COLOR_BG, (sidebar_x + 15, ai_box_y, SIDEBAR_WIDTH - 30, 200), border_radius=6)
    state.screen.blit(state.font_small.render("REAL-TIME AI COACH", True, HEX_GREEN), (sidebar_x + 25, ai_box_y + 15))

    words = state.ai_advice.split(" ")
    line = ""
    row_y = ai_box_y + 45
    for w in words:
        test_line = line + w + " "
        if state.font_small.size(test_line)[0] < (SIDEBAR_WIDTH - 50):
            line = test_line
        else:
            state.screen.blit(state.font_small.render(line, True, COLOR_TEXT), (sidebar_x + 25, row_y))
            line = w + " "
            row_y += 20
    state.screen.blit(state.font_small.render(line, True, COLOR_TEXT), (sidebar_x + 25, row_y))


# --- RUNTIME LOOPS ---
def main():
    state = GameState()

    while True:
        if state.current_state == "MENU":
            state.screen.fill(COLOR_BG)

            state.screen.blit(state.font_title.render("NEON SERPENT PROTOCOL", True, HEX_PINK), (50, 60))
            state.screen.blit(
                state.font_small.render("RESIZABLE WINDOW ACTIVE — Drag corners to resize anytime", True, COLOR_MUTED),
                (50, 110))

            draw_snake_preview(state.screen, 80, 200, SKIN_COLORS[state.p1_skin_idx], state.font_body,
                               f"P1 Skin: {SKIN_NAMES[state.p1_skin_idx]}")
            state.screen.blit(state.font_small.render("Press [A] to cycle P1 Color", True, COLOR_MUTED), (80, 230))

            draw_snake_preview(state.screen, 400, 200, SKIN_COLORS[state.p2_skin_idx], state.font_body,
                               f"P2 Skin: {SKIN_NAMES[state.p2_skin_idx]}")
            state.screen.blit(state.font_small.render("Press [L] to cycle P2 Color", True, COLOR_MUTED), (400, 230))

            mode_desc = "MULTIPLAYER [TWO-PLAYER CO-OP]" if state.is_multiplayer else "SINGLE PLAYER SOLOMODE"
            pygame.draw.rect(state.screen, COLOR_SIDEBAR, (80, 300, 450, 50), border_radius=4)
            state.screen.blit(state.font_body.render(f"MODE: {mode_desc}", True, HEX_YELLOW), (100, 315))
            state.screen.blit(state.font_small.render("Press [M] to change game mode", True, COLOR_MUTED), (80, 360))

            state.screen.blit(
                state.font_body.render("Press [ENTER] to initialize connection and play", True, HEX_GREEN), (80, 450))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    state.screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                    state.reset_game_data()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        state.reset_game_data()
                        state.current_state = "PLAYING"
                    elif event.key == pygame.K_a:
                        state.p1_skin_idx = (state.p1_skin_idx + 1) % len(SKIN_COLORS)
                    elif event.key == pygame.K_l:
                        state.p2_skin_idx = (state.p2_skin_idx + 1) % len(SKIN_COLORS)
                    elif event.key == pygame.K_m:
                        state.is_multiplayer = not state.is_multiplayer

            pygame.display.flip()
            state.clock.tick(30)

        elif state.current_state == "PLAYING":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    state.screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                    state.recalculate_grid_dimensions()
                elif event.type == pygame.KEYDOWN:
                    # Player 1 WASD input assignments (with anti-self-turn validation buffers)
                    if event.key == pygame.K_w and state.dir1 != DOWN:
                        state.next_dir1 = UP
                    elif event.key == pygame.K_s and state.dir1 != UP:
                        state.next_dir1 = DOWN
                    elif event.key == pygame.K_a and state.dir1 != RIGHT:
                        state.next_dir1 = LEFT
                    elif event.key == pygame.K_d and state.dir1 != LEFT:
                        state.next_dir1 = RIGHT

                    # Player 2 Arrow Input Keys assignments
                    elif event.key == pygame.K_UP and state.dir2 != DOWN:
                        state.next_dir2 = UP
                    elif event.key == pygame.K_DOWN and state.dir2 != UP:
                        state.next_dir2 = DOWN
                    elif event.key == pygame.K_LEFT and state.dir2 != RIGHT:
                        state.next_dir2 = LEFT
                    elif event.key == pygame.K_RIGHT and state.dir2 != LEFT:
                        state.next_dir2 = RIGHT

            # Update current directions to validated buffered values
            state.dir1 = state.next_dir1
            state.dir2 = state.next_dir2

            if state.ghost_mode_active:
                state.powerup_timer -= 1
                if state.powerup_timer <= 0:
                    state.ghost_mode_active = False

            # Update Player 1 Position Engine
            if state.alive1:
                h1 = state.snake1[0]
                new_h1 = (h1[0] + state.dir1[0], h1[1] + state.dir1[1])

                # Boundary Checks
                if (new_h1[0] < 0 or new_h1[0] >= state.grid_width or
                        new_h1[1] < 0 or new_h1[1] >= state.grid_height):
                    if state.ghost_mode_active:
                        new_h1 = (new_h1[0] % state.grid_width, new_h1[1] % state.grid_height)
                    else:
                        state.alive1 = False

                # Precise Collision logic checks
                if state.alive1:
                    # Snapping against itself or dynamic obstacles
                    if new_h1 in state.snake1 or new_h1 in state.obstacles:
                        state.alive1 = False
                    # Snapping against Player 2 body blocks
                    elif state.is_multiplayer and state.alive2 and new_h1 in state.snake2:
                        state.alive1 = False

                if state.alive1:
                    state.snake1.insert(0, new_h1)
                    if new_h1 == state.food_pos:
                        state.score1 += 1
                        state.spawn_food()
                        state.spawn_powerup()
                    elif new_h1 == state.powerup_pos:
                        state.ghost_mode_active = True
                        state.powerup_timer = 90
                        state.powerup_pos = None
                    else:
                        state.snake1.pop()

            # Update Player 2 Position Engine
            if state.is_multiplayer and state.alive2:
                h2 = state.snake2[0]
                new_h2 = (h2[0] + state.dir2[0], h2[1] + state.dir2[1])

                if (new_h2[0] < 0 or new_h2[0] >= state.grid_width or
                        new_h2[1] < 0 or new_h2[1] >= state.grid_height):
                    if state.ghost_mode_active:
                        new_h2 = (new_h2[0] % state.grid_width, new_h2[1] % state.grid_height)
                    else:
                        state.alive2 = False

                if state.alive2:
                    if new_h2 in state.snake2 or new_h2 in state.obstacles:
                        state.alive2 = False
                    elif state.alive1 and new_h2 in state.snake1:
                        state.alive2 = False

                if state.alive2:
                    state.snake2.insert(0, new_h2)
                    if new_h2 == state.food_pos:
                        state.score2 += 1
                        state.spawn_food()
                        state.spawn_powerup()
                    elif new_h2 == state.powerup_pos:
                        state.ghost_mode_active = True
                        state.powerup_timer = 90
                        state.powerup_pos = None
                    else:
                        state.snake2.pop()

            # Global Match End rules validation check
            if not state.alive1 and (not state.is_multiplayer or not state.alive2):
                final_high = max(state.score1, state.score2) if state.is_multiplayer else state.score1
                if final_high > state.high_score:
                    state.high_score = final_high
                state.current_state = "GAME_OVER"

            run_ai_coach_analysis(state)

            # Draw Everything
            state.screen.fill(COLOR_BG)

            for x in range(state.grid_width):
                for y in range(state.grid_height):
                    pygame.draw.rect(state.screen, COLOR_GRID,
                                     (x * state.grid_size, y * state.grid_size, state.grid_size, state.grid_size), 1)

            for obs in state.obstacles:
                pygame.draw.rect(state.screen, HEX_BLUE,
                                 (obs[0] * state.grid_size, obs[1] * state.grid_size, state.grid_size - 1,
                                  state.grid_size - 1))

            pygame.draw.ellipse(state.screen, HEX_PINK,
                                (state.food_pos[0] * state.grid_size + 2, state.food_pos[1] * state.grid_size + 2,
                                 state.grid_size - 4, state.grid_size - 4))

            if state.powerup_pos:
                pygame.draw.rect(state.screen, HEX_YELLOW, (state.powerup_pos[0] * state.grid_size + 4,
                                                            state.powerup_pos[1] * state.grid_size + 4,
                                                            state.grid_size - 8, state.grid_size - 8), border_radius=4)

            if state.alive1:
                for seg in state.snake1:
                    pygame.draw.rect(state.screen, SKIN_COLORS[state.p1_skin_idx],
                                     (seg[0] * state.grid_size + 1, seg[1] * state.grid_size + 1, state.grid_size - 2,
                                      state.grid_size - 2), border_radius=4)

            if state.is_multiplayer and state.alive2:
                for seg in state.snake2:
                    pygame.draw.rect(state.screen, SKIN_COLORS[state.p2_skin_idx],
                                     (seg[0] * state.grid_size + 1, seg[1] * state.grid_size + 1, state.grid_size - 2,
                                      state.grid_size - 2), border_radius=4)

            draw_sidebar_dashboard(state)

            pygame.display.flip()
            state.clock.tick(state.game_speed)

        elif state.current_state == "GAME_OVER":
            overlay = pygame.Surface(state.screen.get_size())
            overlay.set_alpha(10)
            overlay.fill(COLOR_BG)
            state.screen.blit(overlay, (0, 0))

            w, h = state.screen.get_size()
            state.screen.blit(state.font_title.render("GAME OVER", True, HEX_PINK), (100, h // 2 - 80))

            summary_msg = f"Final Scores -> P1: {state.score1}" + (
                f" | P2: {state.score2}" if state.is_multiplayer else "")
            state.screen.blit(state.font_body.render(summary_msg, True, COLOR_TEXT), (100, h // 2 - 20))
            state.screen.blit(
                state.font_small.render("Press [ENTER] to retry cycle or [ESC] for Terminal Main Menu", True,
                                        COLOR_MUTED), (100, h // 2 + 30))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.VIDEORESIZE:
                    state.screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                    state.recalculate_grid_dimensions()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        state.reset_game_data()
                        state.current_state = "PLAYING"
                    elif event.key == pygame.K_ESCAPE:
                        state.current_state = "MENU"

            pygame.display.flip()
            state.clock.tick(15)


if __name__ == "__main__":
    main()