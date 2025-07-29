import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import random
import math
import sys
import os
from OpenGL.GLUT import glutInit, glutBitmapCharacter, GLUT_BITMAP_HELVETICA_18

# ---------------------- Konstanta ----------------------
GRID_SIZE      = 20
SNAKE_SPEED    = 10
OBSTACLE_COUNT = 30
HIGH_SCORE_FILE = "highscore.txt"

# ---------------------- Suara ----------------------
# def initialize_sounds():
#     pygame.mixer.init()
#     sounds = {
#         'eat': pygame.mixer.Sound('eat.mp3'),
#         'death': pygame.mixer.Sound('crash.mp3'),
#         'background': pygame.mixer.Sound('game_music.mp3')
#     }
#     for sound_name, sound_file in sounds.items():
#         try:
#             sound_file.get_length()
#         except:
#             print(f"Sound '{sound_name}' tidak tersedia. Membuat sound default.")
#             create_default_sound(sound_name)
#             sounds[sound_name] = pygame.mixer.Sound(f'sounds/{sound_name}.mp3')
    
#     sounds['background'].set_volume(0.5)
#     return sounds

# def create_default_sound(sound_name):
#     if not os.path.exists('sounds'):
#         os.makedirs('sounds')
    
#     try:
#         import numpy as np
#         from pygame import sndarray
        
#         sample_rate = 44100
#         if sound_name == 'eat':
#             duration = 0.2
#             t = np.linspace(0, duration, int(duration * sample_rate), False)
#             wave = np.sin(2 * np.pi * 800 * t) * np.exp(-5 * t)
#         elif sound_name == 'death':
#             duration = 0.5
#             t = np.linspace(0, duration, int(duration * sample_rate), False)
#             wave = np.sin(2 * np.pi * 200 * t) * np.exp(-3 * t) + np.sin(2 * np.pi * 150 * t) * np.exp(-8 * t)
#         else:  
#             duration = 2.0
#             t = np.linspace(0, duration, int(duration * sample_rate), False)
#             wave = 0.2 * np.sin(2 * np.pi * 50 * t) + 0.1 * np.sin(2 * np.pi * 80 * t)
        
#         wave = np.clip(wave, -1, 1)
#         sound = np.int16(wave * 32767)
#         sound_obj = sndarray.make_sound(sound.astype(np.int16))
#         pygame.mixer.Sound.save(sound_obj, f'sounds/{sound_name}.wav')
#     except ImportError:
#         with open(f'sounds/{sound_name}.mp3', 'wb') as f:
#             f.write(b'RIFF\x24\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88\x58\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00')

# ---------------------- Utilitas ----------------------
def draw_gradient_rect(surface, rect, color_from, color_to):
    """Isian gradien vertikal RGBA pada rect."""
    grad = pygame.Surface((1, rect.height), pygame.SRCALPHA)
    for y in range(rect.height):
        t = y / rect.height
        r = color_from[0] + (color_to[0] - color_from[0]) * t
        g = color_from[1] + (color_to[1] - color_from[1]) * t
        b = color_from[2] + (color_to[2] - color_from[2]) * t
        a = color_from[3] + (color_to[3] - color_from[3]) * t
        grad.set_at((0, y), (int(r), int(g), int(b), int(a)))
    grad = pygame.transform.scale(grad, (rect.width, rect.height))
    surface.blit(grad, rect.topleft)

def find_safe_start_position(obstacles, min_distance=5):
    candidates = []
    for x in range(-GRID_SIZE + min_distance, GRID_SIZE - min_distance + 1):
        for y in range(-GRID_SIZE + min_distance, GRID_SIZE - min_distance + 1):
            if all(abs(x - ox) > min_distance or abs(y - oy) > min_distance for ox, oy in obstacles):
                candidates.append((x, y))
    return random.choice(candidates) if candidates else (0, 0)

# ---------------------- Kelas Game ---------------------
class Snake:
    def __init__(self, obstacles):
        start_pos = find_safe_start_position(obstacles)
        self.direction = (1, 0)  # arah ke kanan
        # Tambahkan dua segmen ke kiri dari kepala
        self.body = [
            start_pos,
            (start_pos[0] - 1, start_pos[1]),
            (start_pos[0] - 2, start_pos[1])
        ]
        self.grow = False


    def move(self):
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        if (new_head in self.body or
            not (-GRID_SIZE <= new_head[0] <= GRID_SIZE) or
            not (-GRID_SIZE <= new_head[1] <= GRID_SIZE)):
            return False

        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
        return True

    def change_direction(self, direction):
        if (direction[0] != self.direction[0] or direction[1] != self.direction[1]):
            self.direction = direction

    def eat(self):
        self.grow = True

class Food:
    def __init__(self, obstacles):
        self.position = self.spawn(obstacles)
        self.pulse_time = 0

    def spawn(self, obstacles):
        while True:
            pos = (random.randint(-GRID_SIZE, GRID_SIZE),
                   random.randint(-GRID_SIZE, GRID_SIZE))
            if pos not in obstacles:
                return pos

    def draw(self):
        self.pulse_time += 0.5 
        scale = 1.0 + 0.2 * math.sin(self.pulse_time) 
        draw_shadow_cube(*self.position)
        draw_sphere(*self.position, radius=0.5, color=(1.0, 0.0, 0.0), pulse_scale=scale)


class Obstacle:
    def __init__(self):
        self.positions = self.spawn_obstacles()

    def spawn_obstacles(self):
        return [(random.randint(-GRID_SIZE, GRID_SIZE),
                 random.randint(-GRID_SIZE, GRID_SIZE))
                for _ in range(OBSTACLE_COUNT)]

    def draw(self):
        for pos in self.positions:
            draw_shadow_cube(*pos)
            draw_cube(*pos, color=(0.5, 0.5, 0.5))

    def check_collision(self, position):
        return position in self.positions

# ---------------------- Utilitas OpenGL ----------------
def draw_cube(x, y, color=(0.0, 1.0, 0.0)):
    size = 0.5
    z = 0
    vertices = [
        (x - size, y - size, z - size), (x + size, y - size, z - size),
        (x + size, y + size, z - size), (x - size, y + size, z - size),
        (x - size, y - size, z + size), (x + size, y - size, z + size),
        (x + size, y + size, z + size), (x - size, y + size, z + size),
    ]
    faces = [
        (0, 1, 2, 3), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (1, 2, 6, 5), (0, 3, 7, 4),
    ]
    glColor3f(*color)
    glBegin(GL_QUADS)
    for face in faces:
        for v in face:
            glVertex3fv(vertices[v])
    glEnd()

def draw_sphere(x, y, radius=0.5, color=(1.0, 0.0, 0.0), pulse_scale=1.0):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glScalef(pulse_scale, pulse_scale, pulse_scale)
    glColor3f(*color)
    quad = gluNewQuadric()
    gluSphere(quad, radius, 20, 20)
    glPopMatrix()

def draw_hud(screen, score, highscore, font):
    hud = pygame.Surface((220, 70), pygame.SRCALPHA)
    hud.fill((0, 0, 0, 140))
    txt_score = font.render(f"Score : {score}", True, (255, 255, 255))
    txt_high  = font.render(f"High  : {highscore}", True, (255, 215, 0))
    hud.blit(txt_score, (12, 8))
    hud.blit(txt_high , (12, 38))

    # kirim ke OpenGL sebagai piksel
    data = pygame.image.tostring(hud, "RGBA", True)
    glWindowPos2i(10, screen.get_height() - hud.get_height() - 10)
    glDrawPixels(hud.get_width(), hud.get_height(),
                 GL_RGBA, GL_UNSIGNED_BYTE, data)

def draw_shadow_cube(x, y):
    size = 0.5
    z = -0.05
    vertices = [
        (x - size, y - size, z - size), (x + size, y - size, z - size),
        (x + size, y + size, z - size), (x - size, y + size, z - size),
        (x - size, y - size, z + size), (x + size, y - size, z + size),
        (x + size, y + size, z + size), (x - size, y + size, z + size),
    ]
    faces = [
        (0, 1, 2, 3), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (1, 2, 6, 5), (0, 3, 7, 4),
    ]
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(0.1, 0.1, 0.1, 0.3)
    glBegin(GL_QUADS)
    for face in faces:
        for v in face:
            glVertex3fv(vertices[v])
    glEnd()
    glDisable(GL_BLEND)

def draw_snake(snake):
    for seg in snake.body:
        draw_shadow_cube(*seg)
        draw_cube(*seg)

def draw_boundary():
    glColor3f(1.0, 1.0, 0.0)
    for x in range(-GRID_SIZE - 1, GRID_SIZE + 2):
        draw_cube(x, -GRID_SIZE - 1, color=(1.0, 1.0, 0.0))
        draw_cube(x,  GRID_SIZE + 1, color=(1.0, 1.0, 0.0))
    for y in range(-GRID_SIZE, GRID_SIZE + 1):
        draw_cube(-GRID_SIZE - 1, y, color=(1.0, 1.0, 0.0))
        draw_cube( GRID_SIZE + 1, y, color=(1.0, 1.0, 0.0))

def draw_button(surface, text, rect, font,
                color_bg=(0, 128, 0), color_txt=(255, 255, 255)):
    mouse_pos = pygame.mouse.get_pos()
    hover = rect.collidepoint(mouse_pos)

    # lebih terang saat hover
    bg_from = (*[min(255, c + (40 if hover else 0)) for c in color_bg], 220)
    bg_to   = (*[min(255, c + (80 if hover else 40)) for c in color_bg], 220)
    draw_gradient_rect(surface, rect, bg_from, bg_to)

    pygame.draw.rect(surface, (255, 255, 255), rect, width=2, border_radius=10)

    render = font.render(text, True, color_txt)
    surface.blit(render, render.get_rect(center=rect.center))


def draw_text_centered(text, font, surface, y_offset=0):
    render = font.render(text, True, (255, 255, 255))
    rect = render.get_rect(center=(surface.get_width() // 2,
                                   surface.get_height() // 2 + y_offset))
    surface.blit(render, rect)

def level_selection(screen, font):
    easy_btn = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 - 80, 200, 50)
    medium_btn = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 - 10, 200, 50)
    hard_btn = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 + 60, 200, 50)
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 0))

    while True:
        draw_button(overlay, "Easy", easy_btn, font, color_bg=(0, 128, 0))   
        draw_button(overlay, "Medium", medium_btn, font, color_bg=(255, 165, 0)) 
        draw_button(overlay, "Hard", hard_btn, font, color_bg=(128, 0, 0))
        overlay_data = pygame.image.tostring(overlay, "RGBA", True)
        glWindowPos2i(0, 0)
        glDrawPixels(overlay.get_width(), overlay.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, overlay_data)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if easy_btn.collidepoint(pos): return 5
                if medium_btn.collidepoint(pos): return 10
                if hard_btn.collidepoint(pos): return 15

def load_highscore():
    if os.path.isfile(HIGH_SCORE_FILE):
        try:
            with open(HIGH_SCORE_FILE, 'r') as f:
                return int(f.read())
        except:
            return 0
    return 0

def save_highscore(score):
    with open(HIGH_SCORE_FILE, 'w') as f:
        f.write(str(score))

def draw_text_opengl(x, y, text):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    viewport = glGetIntegerv(GL_VIEWPORT)
    gluOrtho2D(0, viewport[2], 0, viewport[3])
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2i(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def game_loop(from_menu=True):
    global SNAKE_SPEED
    highscore = load_highscore()
    score = 0
    # sounds = initialize_sounds()
    background_channel = pygame.mixer.Channel(0)
    effect_channel = pygame.mixer.Channel(1)

    screen = pygame.display.get_surface()
    font       = pygame.font.SysFont("consolas", 32, bold=True)
    small_font = pygame.font.SysFont("consolas", 24, bold=True)

    if not from_menu:
        SNAKE_SPEED = level_selection(screen, font)

    obstacle = Obstacle()
    snake = Snake(obstacle.positions)
    food = Food(obstacle.positions)

    clock = pygame.time.Clock()
    game_over = False
    started = not from_menu

    start_button = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 - 60, 200, 50)
    quit_button = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 + 10, 200, 50)
    play_again_btn = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 + 20, 200, 50)
    back_btn = pygame.Rect(screen.get_width() // 2 - 100, screen.get_height() // 2 + 90, 200, 50)

    translate_z = -60
    rotation_x = 120
    rotation_y = 0

    background_playing = False

    while True:
        clock.tick(SNAKE_SPEED)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == MOUSEBUTTONDOWN and not started:
                pos = pygame.mouse.get_pos()
                if start_button.collidepoint(pos):
                    SNAKE_SPEED = level_selection(screen, font)
                    started = True
                    # Mainkan background music saat game dimulai
                    # background_channel.play(sounds['background'], loops=-1)
                    background_playing = True
                elif quit_button.collidepoint(pos):
                    pygame.quit()
                    sys.exit()
            elif event.type == KEYDOWN and started and not game_over:
                if event.key == K_UP: snake.change_direction((0, -1))
                elif event.key == K_DOWN: snake.change_direction((0, 1))
                elif event.key == K_LEFT: snake.change_direction((-1, 0))
                elif event.key == K_RIGHT: snake.change_direction((1, 0))
                elif event.key == K_w: translate_z += 2
                elif event.key == K_s: translate_z -= 2
                elif event.key == K_a: rotation_y -= 5
                elif event.key == K_d: rotation_y += 5
                elif event.key == K_q: rotation_x -= 5
                elif event.key == K_e: rotation_x += 5
            elif event.type == MOUSEBUTTONDOWN and game_over:
                pos = pygame.mouse.get_pos()
                if play_again_btn.collidepoint(pos):
                    pygame.mixer.stop()
                    return game_loop(from_menu=False)
                elif back_btn.collidepoint(pos):
                    pygame.mixer.stop()
                    return game_loop(from_menu=True)

        if started and not game_over:
            if not background_playing:
                # background_channel.play(sounds['background'], loops=-1)
                background_playing = True
                
            move_result = snake.move()
            if not move_result:
                game_over = True
                background_channel.stop()
                background_playing = False
                # effect_channel.play(sounds['death'])
                
            if snake.body[0] == food.position:
                # effect_channel.play(sounds['eat'])
                snake.eat()
                score += 5
                if score > highscore:
                    highscore = score
                    save_highscore(highscore)
                food.position = food.spawn(obstacle.positions)
                
            if obstacle.check_collision(snake.body[0]):
                game_over = True
                background_channel.stop()
                background_playing = False
                # effect_channel.play(sounds['death'])

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        gluPerspective(60, (screen.get_width() / screen.get_height()), 0.1, 100.0)
        glTranslatef(0.0, 0.0, translate_z)
        glRotatef(rotation_x, 1, 0, 0)
        glRotatef(rotation_y, 0, 1, 0)

        draw_boundary()

        if started:
            draw_snake(snake)
            food.draw()
            obstacle.draw()

        overlay = None
        if not started or game_over:
            overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))

        if not started:
            draw_text_centered("Snake 3D", font, overlay, y_offset=-150)
            draw_text_centered(f"Highscore: {highscore}", small_font, overlay, y_offset=-100)
            draw_button(overlay, "Start", start_button, font)
            draw_button(overlay, "Quit", quit_button, font, color_bg=(128, 0, 0))
        elif game_over:
            draw_text_centered("Game Over!", font, overlay, y_offset=-100)
            draw_text_centered(f"Final Score: {score}", small_font, overlay, y_offset=-50)
            draw_text_centered(f"Highscore: {highscore}", small_font, overlay, y_offset=-20)
            draw_button(overlay, "Play Again", play_again_btn, font)
            draw_button(overlay, "Main Menu", back_btn, font, color_bg=(128, 0, 0))

        if overlay:
            overlay_data = pygame.image.tostring(overlay, "RGBA", True)
            glWindowPos2i(0, 0)
            glDrawPixels(overlay.get_width(), overlay.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, overlay_data)

        if started and not game_over:
            draw_hud(screen, score, highscore, small_font)

        pygame.display.flip()

def main():
    pygame.init()
    pygame.mixer.init()
    glutInit()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Snake 3D")
    gluPerspective(60, (display[0] / display[1]), 0.1, 100.0)
    game_loop()

if __name__ == "__main__":
    main()





