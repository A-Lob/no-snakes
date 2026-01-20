import pygame
import sys
from ai_logic import EasyBrain, MediumBrain, HardBrain
from settings import *
from snake import Snake

DIFFICULTY_SETTINGS = {
    "EASY": {
        "brain": EasyBrain(),
        "max_fruits": float('inf')
    },
    "MEDIUM": {
        "brain": MediumBrain(),
        "max_fruits": 8
    },
    "HARD": {
        "brain": HardBrain(),
        "max_fruits": 5
    }
}

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("No Snakes")
        self.clock = pygame.time.Clock()

        self.state = "MENU"

        self.fruits = []
        self.snake = None
        self.max_fruits = 0
        self.score = 0

        self.snake = Snake(EasyBrain())
        self.current_direction = (1, 0)

        retro_font_name = pygame.font.match_font('pressstart2p', 'couriernew', 'consolas')

        self.font_title = pygame.font.Font(retro_font_name, 60)
        self.font_button = pygame.font.Font(retro_font_name, 30)

        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        self.btn_easy = pygame.Rect(center_x - 100, center_y - 20, 200, 50)
        self.btn_medium = pygame.Rect(center_x - 100, center_y + 50, 200, 50)
        self.btn_hard = pygame.Rect(center_x - 100, center_y + 120, 200, 50)
        self.btn_back_menu = pygame.Rect(center_x - 125, center_y + 100, 250, 50)

    def set_difficulty(self, level_name):
        settings = DIFFICULTY_SETTINGS[level_name]
        brain_instance = settings["brain"]
        self.snake = Snake(brain_instance)
        self.max_fruits = settings["max_fruits"]
        print(f"Dificultad: {level_name} | Max Frutas: {self.max_fruits}")

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:

                    if self.state == "MENU":
                        if self.btn_easy.collidepoint(event.pos):
                            self.set_difficulty("EASY")
                            self.start_game()
                        elif self.btn_medium.collidepoint(event.pos):
                            self.set_difficulty("MEDIUM")
                            self.start_game()
                        elif self.btn_hard.collidepoint(event.pos):
                            self.set_difficulty("HARD")
                            self.start_game()

                    elif self.state == "PLAYING":
                        mouse_x, mouse_y = pygame.mouse.get_pos()
                        grid_x = mouse_x // TILE_SIZE
                        grid_y = mouse_y // TILE_SIZE

                        if 0 <= grid_x < GRID_WIDTH and 0 <= grid_y < GRID_HEIGHT:
                            if len(self.fruits) < self.max_fruits:
                                if [grid_x, grid_y] not in self.snake.body and [grid_x, grid_y] not in self.fruits:
                                    self.fruits.append([grid_x, grid_y])

                    elif self.state == "GAME_OVER":
                        if self.btn_back_menu.collidepoint(event.pos):
                            self.state = "MENU"
                            self.snake.reset()
                            self.fruits = []

    def start_game(self):
        self.state = "PLAYING"
        self.snake.reset()
        self.fruits = []
        self.score = 0

    def update(self):
        if self.state == "GAME_OVER":
            return
        target_fruits = self.fruits if self.state == "PLAYING" else []

        self.snake.think(target_fruits, GRID_WIDTH, GRID_HEIGHT)

        current_head = self.snake.head
        move_vector = self.snake.direction
        new_head = [current_head[0] + move_vector[0], current_head[1] + move_vector[1]]

        will_eat = False
        if self.state == "PLAYING" and new_head in self.fruits:
            will_eat = True
            self.fruits.remove(new_head)
            self.score += 1

        if will_eat:
            collision_obstacles = self.snake.body[1:]
        else:
            collision_obstacles = self.snake.body[1:-1]

        if (new_head in collision_obstacles or
                not (0 <= new_head[0] < GRID_WIDTH) or
                not (0 <= new_head[1] < GRID_HEIGHT)):

            if self.state == "MENU":
                self.snake.reset()
                return

            if self.state == "PLAYING":
                self.state = "GAME_OVER"
                self.snake.reset()
                self.fruits = []
                return

        self.snake.move(grow=will_eat)

    def draw_menu(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        title_shadow = self.font_title.render("NO SNAKES", True, (50, 50, 50))
        title_surf = self.font_title.render("NO SNAKES", True, (120, 255, 120))

        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 4))
        self.screen.blit(title_shadow, (title_rect.x + 4, title_rect.y + 4))
        self.screen.blit(title_surf, title_rect)

        self.draw_button("EASY", self.btn_easy, (100, 255, 255))
        self.draw_button("MEDIUM", self.btn_medium, (255, 255, 100))
        self.draw_button("HARD", self.btn_hard, (255, 100, 100))

    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        center_x = WIDTH // 2
        center_y = HEIGHT // 2

        msg_color = (100, 255, 100)

        win_surf = self.font_title.render("¡ATRAPADA!", True, msg_color)
        win_rect = win_surf.get_rect(center=(center_x, center_y - 100))
        self.screen.blit(win_surf, win_rect)

        score_text = f"Frutas comidas: {self.score}"
        score_surf = self.font_button.render(score_text, True, (255, 255, 255))
        score_rect = score_surf.get_rect(center=(center_x, center_y - 20))
        self.screen.blit(score_surf, score_rect)

        self.draw_button("VOLVER AL MENU", self.btn_back_menu, (255, 100, 100))

    def draw_button(self, text, rect, color):
        mouse_pos = pygame.mouse.get_pos()
        if rect.collidepoint(mouse_pos):
            text_color = (255, 255, 255)
            pygame.draw.rect(self.screen, color, rect, 2)
        else:
            text_color = color

        text_surf = self.font_button.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

    def draw_snake(self):
        total_segments = len(self.snake.body)

        HEAD_COLOR = self.snake.color_head
        TAIL_COLOR = self.snake.color_tail

        for i, segment in enumerate(self.snake.body):
            rect = pygame.Rect(segment[0] * TILE_SIZE, segment[1] * TILE_SIZE, TILE_SIZE, TILE_SIZE)

            if total_segments > 1:
                t = i / (total_segments - 1)
            else:
                t = 0

            red = HEAD_COLOR[0] + (TAIL_COLOR[0] - HEAD_COLOR[0]) * t
            green = HEAD_COLOR[1] + (TAIL_COLOR[1] - HEAD_COLOR[1]) * t
            blue = HEAD_COLOR[2] + (TAIL_COLOR[2] - HEAD_COLOR[2]) * t

            pygame.draw.rect(self.screen, (int(red), int(green), int(blue)), rect)

            if i == 0:
                pygame.draw.circle(self.screen, (0, 0, 0), (rect.x + 8, rect.y + 8), 3)
                pygame.draw.circle(self.screen, (0, 0, 0), (rect.x + 22, rect.y + 8), 3)

    def draw_grid(self):
        self.screen.fill(BG_COLOR)
        for x in range(0, GRID_WIDTH * TILE_SIZE, TILE_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, TILE_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (GRID_WIDTH * TILE_SIZE, y))

    def draw_fruit(self):
        for fruit in self.fruits:
            rect = pygame.Rect(fruit[0] * TILE_SIZE, fruit[1] * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(self.screen, FRUIT_COLOR, rect)

    def run(self):
        while True:
            self.handle_input()
            self.update()

            self.draw_grid()
            self.draw_snake()
            self.draw_fruit()

            if self.state == "MENU":
                self.draw_menu()
            elif self.state == "GAME_OVER":
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()