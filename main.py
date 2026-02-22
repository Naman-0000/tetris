import pygame
import random

# --- INITIALIZATION ---
pygame.init()
pygame.font.init()

# --- CONFIG ---
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
BLOCK_SIZE = 30 
GRID_WIDTH = SCREEN_WIDTH // BLOCK_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // BLOCK_SIZE

# --- SHAPES ---
SHAPES = [
    [[[1, 1, 1, 1]], [[1], [1], [1], [1]]], # I
    [[[1, 1], [1, 1]]], # O
    [[[0, 1, 0], [1, 1, 1]], [[1, 0], [1, 1], [1, 0]], [[1, 1, 1], [0, 1, 0]], [[0, 1], [1, 1], [0, 1]]], # T
    [[[0, 1, 1], [1, 1, 0]], [[1, 0], [1, 1], [0, 1]]], # S
    [[[1, 1, 0], [0, 1, 1]], [[0, 1], [1, 1], [1, 0]]], # Z
    [[[1, 0, 0], [1, 1, 1]], [[1, 1], [1, 0], [1, 0]], [[1, 1, 1], [0, 0, 1]], [[0, 1], [0, 1], [1, 1]]], # J
    [[[0, 0, 1], [1, 1, 1]], [[1, 0], [1, 0], [1, 1]], [[1, 1, 1], [1, 0, 0]], [[1, 1], [0, 1], [0, 1]]]  # L
]

COLORS = [(0, 255, 255), (255, 255, 0), (128, 0, 128), (0, 255, 0), (255, 0, 0), (0, 0, 255), (255, 127, 0)]

class Piece:
    def __init__(self, x, y, shape):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = COLORS[SHAPES.index(shape)]
        self.rotation = 0

def create_grid(locked_pos={}):
    grid = [[(0,0,0) for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            if (x, y) in locked_pos:
                grid[y][x] = locked_pos[(x,y)]
    return grid

def convert_shape_format(piece):
    positions = []
    format = piece.shape[piece.rotation % len(piece.shape)]
    for i, row in enumerate(format):
        for j, column in enumerate(row):
            if column == 1:
                positions.append((piece.x + j, piece.y + i))
    return positions

def valid_space(piece, grid):
    accepted_pos = [[(j, i) for j in range(GRID_WIDTH) if grid[i][j] == (0,0,0)] for i in range(GRID_HEIGHT)]
    accepted_pos = [j for sub in accepted_pos for j in sub]
    formatted = convert_shape_format(piece)
    for pos in formatted:
        if pos not in accepted_pos:
            if pos[1] > -1:
                return False
    return True

def clear_rows(grid, locked):
    inc = 0
    # Search for full rows from bottom to top
    for i in range(len(grid)-1, -1, -1):
        row = grid[i]
        if (0, 0, 0) not in row:
            inc += 1
            # Delete every block in the full row
            for j in range(len(row)):
                try:
                    del locked[(j, i)]
                except:
                    continue
            
            # Shift everything above this row down
            for key in sorted(list(locked.keys()), key=lambda x: x[1])[::-1]:
                x, y = key
                if y < i:
                    newKey = (x, y + 1)
                    locked[newKey] = locked.pop(key)
    return inc

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Tetris Evolution')
    clock = pygame.time.Clock()
    
    locked_positions = {}
    fall_time = 0
    fall_speed = 0.35 # Starting speed
    score = 0
    
    current_piece = Piece(3, 0, random.choice(SHAPES))
    next_piece = random.choice(SHAPES)
    run = True

    while run:
        grid = create_grid(locked_positions)
        fall_time += clock.get_rawtime()
        clock.tick()

        # SPEED UP as you score more
        if score > 50: fall_speed = 0.30
        if score > 150: fall_speed = 0.20
        if score > 300: fall_speed = 0.15

        # GRAVITY
        if fall_time / 1000 > fall_speed:
            fall_time = 0
            current_piece.y += 1
            if not valid_space(current_piece, grid) and current_piece.y > 0:
                current_piece.y -= 1
                for pos in convert_shape_format(current_piece):
                    locked_positions[pos] = current_piece.color
                
                # Check for line clears
                rows_cleared = clear_rows(grid, locked_positions)
                if rows_cleared > 0:
                    score += (rows_cleared * 10)
                
                current_piece = Piece(3, 0, next_piece)
                next_piece = random.choice(SHAPES)
                
                if not valid_space(current_piece, grid):
                    run = False # Game Over

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    current_piece.x -= 1
                    if not valid_space(current_piece, grid): current_piece.x += 1
                if event.key == pygame.K_RIGHT:
                    current_piece.x += 1
                    if not valid_space(current_piece, grid): current_piece.x -= 1
                if event.key == pygame.K_DOWN:
                    current_piece.y += 1
                    if not valid_space(current_piece, grid): current_piece.y -= 1
                if event.key == pygame.K_UP:
                    current_piece.rotation += 1
                    if not valid_space(current_piece, grid): current_piece.rotation -= 1

        # DRAWING
        screen.fill((0,0,0))
        
        # Draw Blocks in Grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                pygame.draw.rect(screen, grid[y][x], (x*BLOCK_SIZE, y*BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 0)
        
        # Draw Current Piece
        for pos in convert_shape_format(current_piece):
            if pos[1] > -1:
                pygame.draw.rect(screen, current_piece.color, (pos[0]*BLOCK_SIZE, pos[1]*BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 0)

        # Draw Grid Borders (Clean Aesthetics)
        for i in range(GRID_HEIGHT):
            pygame.draw.line(screen, (30,30,30), (0, i*BLOCK_SIZE), (SCREEN_WIDTH, i*BLOCK_SIZE))
        for j in range(GRID_WIDTH):
            pygame.draw.line(screen, (30,30,30), (j*BLOCK_SIZE, 0), (j*BLOCK_SIZE, SCREEN_HEIGHT))

        # UI - SCORE
        font = pygame.font.SysFont('arial', 24, bold=True)
        text = font.render(f'SCORE: {score}', True, (255, 255, 255))
        screen.blit(text, (10, 10))

        pygame.display.update()

    print(f"GAME OVER! Your Final Score: {score}")
    pygame.quit()

if __name__ == "__main__":
    main()