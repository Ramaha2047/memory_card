import pygame
import sys
import random


# Инициализация Pygame
pygame.init()


# Константы
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 200
WIDTH = GRID_WIDTH * BLOCK_SIZE + SIDEBAR_WIDTH
HEIGHT = GRID_HEIGHT * BLOCK_SIZE
FPS = 60


# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (40, 40, 40)


# Цвета тетромино
COLORS = [
    (0, 255, 255),    # I - голубой
    (255, 255, 0),    # O - желтый
    (128, 0, 128),    # T - фиолетовый
    (0, 255, 0),      # S - зеленый
    (255, 0, 0),      # Z - красный
    (0, 0, 255),      # J - синий
    (255, 165, 0),    # L - оранжевый
]


# Формы тетромино
SHAPES = [
    # I
    [[1, 1, 1, 1]],
   
    # O
    [[1, 1],
     [1, 1]],
   
    # T
    [[0, 1, 0],
     [1, 1, 1]],
   
    # S
    [[0, 1, 1],
     [1, 1, 0]],
   
    # Z
    [[1, 1, 0],
     [0, 1, 1]],
   
    # J
    [[1, 0, 0],
     [1, 1, 1]],
   
    # L
    [[0, 0, 1],
     [1, 1, 1]],
]


# Создание окна
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Тетрис")
clock = pygame.time.Clock()


# Шрифты
font_small = pygame.font.Font(None, 24)
font_medium = pygame.font.Font(None, 36)
font_large = pygame.font.Font(None, 48)




class Tetromino:
    """Класс тетромино (фигуры)"""
    def __init__(self, x, y, shape_index=None):
        if shape_index is None:
            shape_index = random.randint(0, len(SHAPES) - 1)
       
        self.shape_index = shape_index
        self.shape = SHAPES[shape_index]
        self.color = COLORS[shape_index]
        self.x = x
        self.y = y
        self.rotation = 0
   
    def get_rotated_shape(self):
        """Получить повернутую форму"""
        shape = self.shape
        for _ in range(self.rotation % 4):
            # Поворот на 90 градусов по часовой стрелке
            shape = [[shape[y][x] for y in range(len(shape) - 1, -1, -1)]
                     for x in range(len(shape[0]))]
        return shape
   
    def get_cells(self):
        """Получить список занимаемых клеток"""
        cells = []
        shape = self.get_rotated_shape()
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    cells.append((self.x + x, self.y + y))
        return cells
   
    def draw(self, surface, offset_x=0, offset_y=0, preview=False):
        """Отрисовка тетромино"""
        shape = self.get_rotated_shape()
        block_size = BLOCK_SIZE if not preview else 20
       
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        offset_x + (self.x + x) * block_size,
                        offset_y + (self.y + y) * block_size,
                        block_size - 1,
                        block_size - 1
                    )
                    pygame.draw.rect(surface, self.color, rect)
                    pygame.draw.rect(surface, WHITE, rect, 1)




class TetrisGame:
    """Основной класс игры Тетрис"""
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = None
        self.next_piece = None
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False
       
        # Скорость падения
        self.fall_speed = 30  # Кадров до падения
        self.fall_counter = 0
        self.fast_fall = False
       
        self.spawn_piece()
   
    def spawn_piece(self):
        """Создание новой фигуры"""
        if self.next_piece is None:
            self.current_piece = Tetromino(GRID_WIDTH // 2 - 1, 0)
            self.next_piece = Tetromino(0, 0)
        else:
            self.current_piece = Tetromino(GRID_WIDTH // 2 - 1, 0, self.next_piece.shape_index)
            self.next_piece = Tetromino(0, 0)
       
        # Проверка на game over
        if self.check_collision(self.current_piece):
            self.game_over = True
   
    def check_collision(self, piece, offset_x=0, offset_y=0):
        """Проверка столкновения"""
        for x, y in piece.get_cells():
            check_x = x + offset_x
            check_y = y + offset_y
           
            # Проверка границ
            if check_x < 0 or check_x >= GRID_WIDTH or check_y >= GRID_HEIGHT:
                return True
           
            # Проверка столкновения с другими блоками
            if check_y >= 0 and self.grid[check_y][check_x]:
                return True
       
        return False
   
    def move_piece(self, dx, dy):
        """Движение фигуры"""
        if not self.check_collision(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True
        return False
   
    def rotate_piece(self):
        """Поворот фигуры"""
        old_rotation = self.current_piece.rotation
        self.current_piece.rotation += 1
       
        # Если после поворота есть столкновение, откатываем
        if self.check_collision(self.current_piece):
            self.current_piece.rotation = old_rotation
        else:
            return True
        return False
   
    def lock_piece(self):
        """Закрепление фигуры на поле"""
        for x, y in self.current_piece.get_cells():
            if y >= 0:
                self.grid[y][x] = self.current_piece.color
       
        # Проверка заполненных линий
        self.clear_lines()
       
        # Создание новой фигуры
        self.spawn_piece()
   
    def clear_lines(self):
        """Очистка заполненных линий"""
        lines_to_clear = []
       
        # Находим заполненные линии
        for y in range(GRID_HEIGHT):
            if all(self.grid[y]):
                lines_to_clear.append(y)
       
        # Удаляем линии
        for y in lines_to_clear:
            del self.grid[y]
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])
       
        # Подсчет очков
        if lines_to_clear:
            lines_count = len(lines_to_clear)
            self.lines_cleared += lines_count
           
            # Очки за линии (1 линия - 100, 2 - 300, 3 - 500, 4 - 800)
            scores = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += scores.get(lines_count, 0) * self.level
           
            # Увеличение уровня каждые 10 линий
            self.level = self.lines_cleared // 10 + 1
            self.fall_speed = max(5, 30 - (self.level - 1) * 2)
   
    def hard_drop(self):
        """Мгновенное падение"""
        while self.move_piece(0, 1):
            self.score += 2  # Бонусные очки за быстрое падение
        self.lock_piece()
   
    def update(self):
        """Обновление игры"""
        if self.game_over or self.paused:
            return
       
        # Падение фигуры
        self.fall_counter += 1
        fall_speed = 2 if self.fast_fall else self.fall_speed
       
        if self.fall_counter >= fall_speed:
            self.fall_counter = 0
           
            if not self.move_piece(0, 1):
                self.lock_piece()
   
    def handle_event(self, event):
        """Обработка событий"""
        if event.type == pygame.KEYDOWN:
            if self.game_over:
                if event.key == pygame.K_r:
                    self.__init__()  # Перезапуск игры
                return
           
            if event.key == pygame.K_p:
                self.paused = not self.paused
           
            if self.paused:
                return
           
            if event.key == pygame.K_LEFT:
                self.move_piece(-1, 0)
            elif event.key == pygame.K_RIGHT:
                self.move_piece(1, 0)
            elif event.key == pygame.K_DOWN:
                self.fast_fall = True
            elif event.key == pygame.K_UP or event.key == pygame.K_SPACE:
                self.rotate_piece()
            elif event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
                self.hard_drop()
       
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_DOWN:
                self.fast_fall = False
   
    def draw_grid(self):
        """Отрисовка сетки"""
        # Фон игрового поля
        pygame.draw.rect(screen, DARK_GRAY, (0, 0, GRID_WIDTH * BLOCK_SIZE, HEIGHT))
       
        # Сетка
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(screen, GRAY,
                           (x * BLOCK_SIZE, 0),
                           (x * BLOCK_SIZE, HEIGHT))
       
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(screen, GRAY,
                           (0, y * BLOCK_SIZE),
                           (GRID_WIDTH * BLOCK_SIZE, y * BLOCK_SIZE))
   
    def draw_blocks(self):
        """Отрисовка зафиксированных блоков"""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x]:
                    rect = pygame.Rect(x * BLOCK_SIZE, y * BLOCK_SIZE,
                                     BLOCK_SIZE - 1, BLOCK_SIZE - 1)
                    pygame.draw.rect(screen, self.grid[y][x], rect)
                    pygame.draw.rect(screen, WHITE, rect, 1)
   
    def draw_ghost(self):
        """Отрисовка тени (куда упадет фигура)"""
        ghost = Tetromino(self.current_piece.x, self.current_piece.y,
                         self.current_piece.shape_index)
        ghost.rotation = self.current_piece.rotation
       
        # Опускаем до столкновения
        while not self.check_collision(ghost, 0, 1):
            ghost.y += 1
       
        # Рисуем полупрозрачную тень
        shape = ghost.get_rotated_shape()
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        (ghost.x + x) * BLOCK_SIZE,
                        (ghost.y + y) * BLOCK_SIZE,
                        BLOCK_SIZE - 1,
                        BLOCK_SIZE - 1
                    )
                    pygame.draw.rect(screen, GRAY, rect, 2)
   
    def draw_sidebar(self):
        """Отрисовка боковой панели"""
        sidebar_x = GRID_WIDTH * BLOCK_SIZE
       
        # Фон
        pygame.draw.rect(screen, LIGHT_GRAY, (sidebar_x, 0, SIDEBAR_WIDTH, HEIGHT))
       
        # Заголовок
        title = font_large.render("ТЕТРИС", True, BLACK)
        screen.blit(title, (sidebar_x + 20, 20))
       
        # Счет
        score_text = font_small.render("СЧЁТ:", True, BLACK)
        screen.blit(score_text, (sidebar_x + 20, 80))
        score_value = font_medium.render(str(self.score), True, BLACK)
        screen.blit(score_value, (sidebar_x + 20, 105))
       
        # Уровень
        level_text = font_small.render("УРОВЕНЬ:", True, BLACK)
        screen.blit(level_text, (sidebar_x + 20, 150))
        level_value = font_medium.render(str(self.level), True, BLACK)
        screen.blit(level_value, (sidebar_x + 20, 175))
       
        # Линии
        lines_text = font_small.render("ЛИНИИ:", True, BLACK)
        screen.blit(lines_text, (sidebar_x + 20, 220))
        lines_value = font_medium.render(str(self.lines_cleared), True, BLACK)
        screen.blit(lines_value, (sidebar_x + 20, 245))
       
        # Следующая фигура
        next_text = font_small.render("СЛЕДУЮЩАЯ:", True, BLACK)
        screen.blit(next_text, (sidebar_x + 20, 300))
       
        # Рисуем следующую фигуру
        preview_x = sidebar_x + 50
        preview_y = 340
        self.next_piece.draw(screen, preview_x, preview_y, preview=True)
       
        # Управление
        controls_y = 450
        font_tiny = pygame.font.Font(None, 18)
        controls = [
            "УПРАВЛЕНИЕ:",
            "← → - Движение",
            "↑ - Поворот",
            "↓ - Ускорение",
            "Shift - Сброс",
            "P - Пауза",
            "R - Рестарт"
        ]
       
        for i, text in enumerate(controls):
            control_text = font_tiny.render(text, True, BLACK)
            screen.blit(control_text, (sidebar_x + 10, controls_y + i * 20))
   
    def draw(self):
        """Отрисовка игры"""
        screen.fill(BLACK)
       
        # Игровое поле
        self.draw_grid()
        self.draw_blocks()
       
        if not self.game_over:
            # Тень
            self.draw_ghost()
            # Текущая фигура
            if self.current_piece:
                self.current_piece.draw(screen)
       
        # Боковая панель
        self.draw_sidebar()
       
        # Пауза
        if self.paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
           
            pause_text = font_large.render("ПАУЗА", True, WHITE)
            pause_rect = pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            screen.blit(pause_text, pause_rect)
       
        # Game Over
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
           
            gameover_text = font_large.render("ИГРА ОКОНЧЕНА", True, WHITE)
            gameover_rect = gameover_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
            screen.blit(gameover_text, gameover_rect)
           
            score_text = font_medium.render(f"Счёт: {self.score}", True, WHITE)
            score_rect = score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            screen.blit(score_text, score_rect)
           
            restart_text = font_small.render("Нажмите R для перезапуска", True, WHITE)
            restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
            screen.blit(restart_text, restart_rect)
       
        pygame.display.flip()




def main():
    """Главная функция"""
    game = TetrisGame()
   
    running = True
    while running:
        clock.tick(FPS)
       
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            game.handle_event(event)
       
        game.update()
        game.draw()
   
    pygame.quit()
    sys.exit()




if __name__ == "__main__":
    main()
