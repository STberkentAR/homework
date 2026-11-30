import pygame
import sys
import random
import math

pygame.init()

# ---------- Константы и Экран ----------
TILE = 32
SCREEN_W, SCREEN_H = 1550, 800
WORLD_W, WORLD_H = 100, 60
AIR, DIRT, GRASS, STONE, WOOD, LEAVES = 0, 1, 2, 3, 4, 5

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED)
pygame.display.set_caption("2D Minecraft-like")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 20)
small_font = pygame.font.SysFont("Arial", 18, bold=True)
popup_font = pygame.font.SysFont("Arial", 20, bold=True)
menu_font = pygame.font.SysFont("Arial", 80, bold=True)
btn_font = pygame.font.SysFont("Arial", 40)

# ---------- Загрузка текстур ----------
# Небо, облако и солнце теперь создаются кодом (tiles.png больше не нужен)
TEX_SKY = pygame.Surface((TILE, TILE)); TEX_SKY.fill((110, 170, 230))
TEX_CLOUD = pygame.Surface((TILE, TILE)); TEX_CLOUD.fill((255, 255, 255))
TEX_SUN = pygame.Surface((TILE, TILE)); TEX_SUN.fill((255, 255, 0))

# Блоки загружаются из твоих файлов
TEX_GRASS  = pygame.transform.scale(pygame.image.load("трова.png").convert_alpha(), (TILE, TILE))
TEX_DIRT   = pygame.transform.scale(pygame.image.load("земля.png").convert_alpha(), (TILE, TILE))
TEX_STONE  = pygame.transform.scale(pygame.image.load("kamen.png").convert_alpha(), (TILE, TILE))
TEX_WOOD   = pygame.transform.scale(pygame.image.load("derevoebanoe.png").convert_alpha(), (TILE, TILE))
TEX_LEAVES = pygame.transform.scale(pygame.image.load("listva1.png").convert_alpha(), (TILE, TILE))

BLOCK_TEXTURES = {GRASS: TEX_GRASS, DIRT: TEX_DIRT, STONE: TEX_STONE, WOOD: TEX_WOOD, LEAVES: TEX_LEAVES}
BLOCK_NAMES = {GRASS: "Трава", DIRT: "Земля", STONE: "Камень", WOOD: "Дерево", LEAVES: "Листва"}

TEX_CRACK1 = pygame.transform.scale(pygame.image.load("treshina1.png").convert_alpha(), (TILE, TILE))
TEX_CRACK2 = pygame.transform.scale(pygame.image.load("treshina2.png").convert_alpha(), (TILE, TILE))
TEX_CRACK3 = pygame.transform.scale(pygame.image.load("treshina3.png").convert_alpha(), (TILE, TILE))
CRACK_TEXTURES = {1: TEX_CRACK1, 2: TEX_CRACK2, 3: TEX_CRACK3}

# Настройки Интерфейса
SLOT_SIZE = 56
TOOLBAR_W = SLOT_SIZE * 10
INVENTORY_W, INVENTORY_H = SLOT_SIZE * 10, SLOT_SIZE * 5

# Загрузка анимаций
def load_anim(filename, count):
    img = pygame.image.load(filename).convert_alpha()
    return [img.subsurface((i * 128, 0, 128, 128)) for i in range(count) if (i * 128) + 128 <= img.get_width()]

ANIM_IDLE    = load_anim("пакой в богатстве.png", 6)
ANIM_WALK    = load_anim("Walk.png", 8)
ANIM_JUMP    = load_anim("Jump.png", 10)
ANIM_ATTACK1 = load_anim("Attack_1.png", 4)
ANIM_ATTACK2 = load_anim("Attack_2.png", 3)

class Animation:
    def __init__(self, frames, speed=0.2, loop=True):
        self.frames, self.speed, self.loop = frames, speed, loop
        self.current_frame, self.timer, self.finished = 0, 0, False

    def update(self):
        if not self.loop and self.finished: return
        self.timer += self.speed
        if self.timer >= 1:
            self.timer = 0
            self.current_frame += 1
            if self.current_frame >= len(self.frames):
                if self.loop: self.current_frame = 0
                else:
                    self.current_frame = len(self.frames) - 1
                    self.finished = True

    def get_image(self): return self.frames[self.current_frame]
    def reset(self): self.current_frame, self.timer, self.finished = 0, 0, False

# ---------- Игровые данные ----------
inventory = [None] * 50
selected_slot = 0
inventory_open = False
floating_texts = []
block_damage = {}
mining_timer = 0
current_mining_tile = None

# ---------- Состояния игры ----------
game_state = "menu"
btn_play = pygame.Rect(SCREEN_W // 2 - 180, 350, 360, 70)
btn_exit = pygame.Rect(SCREEN_W // 2 - 180, 470, 360, 70)

def add_item(block_id, tx, ty):
    for i in range(50):
        if inventory[i] and inventory[i]['id'] == block_id and inventory[i]['count'] < 64:
            inventory[i]['count'] += 1
            break
    else:
        for i in range(50):
            if not inventory[i]:
                inventory[i] = {'id': block_id, 'count': 1}
                break
    floating_texts.append({"x": tx * TILE + TILE//2, "y": ty * TILE, "text": "+1 " + BLOCK_NAMES[block_id], "life": 60})

# ---------- Генерация мира ----------
world = [[AIR] * WORLD_W for _ in range(WORLD_H)]
surface_heights = []

for x in range(WORLD_W):
    h = int(30 + math.sin(x / 15.0) * 5 + math.sin(x / 5.0) * 2 + math.sin(x / 40.0) * 8)
    h = max(10, min(WORLD_H - 10, h))
    surface_heights.append(h)
    for y in range(h, WORLD_H):
        world[y][x] = GRASS if y == h else (DIRT if y < h + 4 else STONE)

last_tree_x = -10
for x in range(3, WORLD_W - 3):
    h = surface_heights[x]
    if world[h][x] == GRASS and random.random() < 0.15 and (x - last_tree_x > 4) and h - 8 > 0:
        last_tree_x = x
        trunk_h = random.randint(4, 6)
        for ty in range(h - 1, h - trunk_h - 1, -1): world[ty][x] = WOOD
        top_y = h - trunk_h
        for ly in range(top_y - 2, top_y + 2):
            for lx in range(x - 2, x + 3):
                if abs(lx - x) + abs(ly - top_y) <= 3 and 0 <= lx < WORLD_W and 0 <= ly < WORLD_H:
                    if world[ly][lx] == AIR: world[ly][lx] = LEAVES

# ---------- Класс Игрока ----------
class Player:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.w, self.h = 20, 50
        self.vx, self.vy = 0, 0
        self.speed, self.jump = 4, -11
        self.on_ground, self.facing_right = False, True
        self.anim_idle = Animation(ANIM_IDLE, 0.1)
        self.anim_walk = Animation(ANIM_WALK, 0.2)
        self.anim_jump = Animation(ANIM_JUMP, 0.25, False)
        self.anim_attack1 = Animation(ANIM_ATTACK1, 0.15, False)
        self.anim_attack2 = Animation(ANIM_ATTACK2, 0.15, False)
        self.current_anim = self.anim_idle
        self.attacking, self.attack_type = False, 1

    def start_attack(self):
        if not self.attacking:
            self.attacking = True
            if self.attack_type == 1:
                self.anim_attack1.reset(); self.current_anim = self.anim_attack1; self.attack_type = 2
            else:
                self.anim_attack2.reset(); self.current_anim = self.anim_attack2; self.attack_type = 1

    def rect(self): return pygame.Rect(self.x, self.y, self.w, self.h)

    def collides(self, rect, is_vertical=False):
        left, right = int(rect.left // TILE), int((rect.right - 1) // TILE)
        top, bottom = int(rect.top // TILE), (int(rect.bottom // TILE) if is_vertical else int((rect.bottom - 1) // TILE))
        for ty in range(top, bottom + 1):
            for tx in range(left, right + 1):
                if not (0 <= tx < WORLD_W and 0 <= ty < WORLD_H) or world[ty][tx] != AIR: return True
        return False

    def update(self, keys):
        self.vx, moving = 0, False
        if not self.attacking:
            if keys[pygame.K_a] or keys[pygame.K_LEFT]: self.vx, self.facing_right, moving = -self.speed, False, True
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.vx, self.facing_right, moving = self.speed, True, True

        self.vy = min(15, self.vy + 0.6)
        self.x += self.vx
        if self.collides(self.rect(), False):
            self.x = (int(self.x // TILE) * TILE + TILE - self.w) if self.vx > 0 else (int((self.x + self.w) // TILE) * TILE)
            self.vx = 0

        self.y += self.vy
        self.on_ground = False
        if self.collides(self.rect(), True):
            if self.vy > 0:
                self.on_ground = True
                self.y = int((self.y + self.h) // TILE) * TILE - self.h
            elif self.vy < 0:
                self.y = int(self.y // TILE) * TILE + TILE
            self.vy = 0

        if self.attacking and self.current_anim.finished: self.attacking = False
        elif not self.attacking:
            self.current_anim = self.anim_jump if not self.on_ground else (self.anim_walk if moving else self.anim_idle)
        self.current_anim.update()

    def draw(self, surf, cam_x, cam_y):
        img = self.current_anim.get_image()
        if not self.facing_right: img = pygame.transform.flip(img, True, False)
        surf.blit(img, (self.x - cam_x - (img.get_width() - self.w) // 2, self.y - cam_y - (img.get_height() - self.h)))

start_x, start_y = WORLD_W // 2 * TILE, (surface_heights[WORLD_W // 2] - 2) * TILE
player = Player(start_x, start_y)

clouds = [{"x": random.randint(0, SCREEN_W), "y": random.randint(20, 200), "speed": random.uniform(0.2, 0.5)} for _ in range(15)]
cam_x, cam_y = 0, 0

# ---------- Отрисовка ----------
def draw_background():
    for x in range(0, SCREEN_W, TILE):
        for y in range(0, SCREEN_H, TILE): screen.blit(TEX_SKY, (x, y))
    screen.blit(pygame.transform.scale(TEX_SUN, (110, 110)), (SCREEN_W - 140, 30))
    for c in clouds:
        c["x"] -= c["speed"]
        if c["x"] < -100: c["x"], c["y"] = SCREEN_W + 100, random.randint(20, 200)
        px = c["x"] - (cam_x * 0.2) % SCREEN_W
        screen.blit(pygame.transform.scale(TEX_CLOUD, (128, 64)), (px, c["y"]))

def draw_scene():
    global cam_x, cam_y
    cam_x += (player.x - SCREEN_W // 2 - cam_x) * 0.15
    cam_y += (player.y - SCREEN_H // 2 - cam_y) * 0.15

    draw_background()

    for ty in range(max(0, int(cam_y // TILE)), min(WORLD_H, int((cam_y + SCREEN_H) // TILE) + 1)):
        for tx in range(max(0, int(cam_x // TILE)), min(WORLD_W, int((cam_x + SCREEN_W) // TILE) + 1)):
            block = world[ty][tx]
            if block != AIR:
                screen.blit(BLOCK_TEXTURES[block], (tx * TILE - cam_x, ty * TILE - cam_y))
                if (tx, ty) in block_damage:
                    screen.blit(CRACK_TEXTURES[block_damage[(tx, ty)]], (tx * TILE - cam_x, ty * TILE - cam_y))

    player.draw(screen, cam_x, cam_y)
    for ft in floating_texts[:]:
        ft["y"] -= 1; ft["life"] -= 1
        alpha = min(255, ft["life"] * 5)
        txt = popup_font.render(ft["text"], True, (255, 255, 255)); txt.set_alpha(alpha)
        shd = popup_font.render(ft["text"], True, (0, 0, 0)); shd.set_alpha(alpha)
        screen.blit(shd, (ft["x"] - cam_x - txt.get_width() // 2 + 1, ft["y"] - cam_y + 1))
        screen.blit(txt, (ft["x"] - cam_x - txt.get_width() // 2, ft["y"] - cam_y))
        if ft["life"] <= 0: floating_texts.remove(ft)

def draw_ui():
    def draw_slot(x, y, item):
        pygame.draw.rect(screen, (80, 80, 80), (x, y, SLOT_SIZE, SLOT_SIZE))
        pygame.draw.line(screen, (40, 40, 40), (x, y), (x + SLOT_SIZE, y), 2)
        pygame.draw.line(screen, (40, 40, 40), (x, y), (x, y + SLOT_SIZE), 2)
        pygame.draw.line(screen, (160, 160, 160), (x, y + SLOT_SIZE - 2), (x + SLOT_SIZE, y + SLOT_SIZE - 2), 2)
        pygame.draw.line(screen, (160, 160, 160), (x + SLOT_SIZE - 2, y), (x + SLOT_SIZE - 2, y + SLOT_SIZE), 2)
        if item:
            icon = pygame.transform.scale(BLOCK_TEXTURES[item['id']], (42, 42))
            screen.blit(icon, (x + 7, y + 7))
            if item['count'] > 1:
                txt = small_font.render(str(item['count']), True, (255, 255, 255))
                screen.blit(small_font.render(str(item['count']), True, (0, 0, 0)), (x + SLOT_SIZE - txt.get_width() - 3, y + SLOT_SIZE - txt.get_height() - 1))
                screen.blit(txt, (x + SLOT_SIZE - txt.get_width() - 4, y + SLOT_SIZE - txt.get_height() - 2))

    t_x, t_y = (SCREEN_W - TOOLBAR_W) // 2, SCREEN_H - SLOT_SIZE - 10
    pygame.draw.rect(screen, (30, 30, 30), (t_x - 4, t_y - 4, TOOLBAR_W + 8, SLOT_SIZE + 8))
    pygame.draw.rect(screen, (150, 150, 150), (t_x - 4, t_y - 4, TOOLBAR_W + 8, SLOT_SIZE + 8), 2)
    for i in range(10):
        draw_slot(t_x + i * SLOT_SIZE, t_y, inventory[i])
    pygame.draw.rect(screen, (255, 255, 255), (t_x + selected_slot * SLOT_SIZE - 2, t_y - 2, SLOT_SIZE + 4, SLOT_SIZE + 4), 3)

    if inventory_open:
        i_x, i_y = (SCREEN_W - INVENTORY_W) // 2, (SCREEN_H - INVENTORY_H) // 2 - 50
        pygame.draw.rect(screen, (30, 30, 30), (i_x - 10, i_y - 10, INVENTORY_W + 20, INVENTORY_H + 20))
        pygame.draw.rect(screen, (150, 150, 150), (i_x - 10, i_y - 10, INVENTORY_W + 20, INVENTORY_H + 20), 2)
        for i in range(10, 50):
            draw_slot(i_x + ((i - 10) % 10) * SLOT_SIZE, i_y + ((i - 10) // 10) * SLOT_SIZE, inventory[i])

def draw_menu():
    draw_background()
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    title = menu_font.render("2D MINECRAFT", True, (255, 255, 255))
    screen.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 150))

    mx, my = pygame.mouse.get_pos()
    
    color_play = (100, 200, 100) if btn_play.collidepoint((mx, my)) else (50, 150, 50)
    pygame.draw.rect(screen, color_play, btn_play, border_radius=10)
    play_text = btn_font.render("Играть", True, (255, 255, 255))
    screen.blit(play_text, (btn_play.centerx - play_text.get_width() // 2, btn_play.centery - play_text.get_height() // 2))

    color_exit = (200, 100, 100) if btn_exit.collidepoint((mx, my)) else (150, 50, 50)
    pygame.draw.rect(screen, color_exit, btn_exit, border_radius=10)
    exit_text = btn_font.render("Выход", True, (255, 255, 255))
    screen.blit(exit_text, (btn_exit.centerx - exit_text.get_width() // 2, btn_exit.centery - exit_text.get_height() // 2))

# ---------- Взаимодействие с миром ----------
def modify_world(mx, my, is_left):
    global mining_timer, current_mining_tile
    tx, ty = int((mx + cam_x) // TILE), int((my + cam_y) // TILE)
    if not (0 <= tx < WORLD_W and 0 <= ty < WORLD_H): return
    if (tx, ty) == (int((player.x + player.w/2)//TILE), int((player.y + player.h/2)//TILE)): return

    if is_left:
        if world[ty][tx] == AIR: return
        if current_mining_tile != (tx, ty): current_mining_tile, mining_timer = (tx, ty), 0
        mining_timer += 1
        if mining_timer > 5: block_damage[(tx, ty)] = 1
        if mining_timer > 10: block_damage[(tx, ty)] = 2
        if mining_timer > 15: block_damage[(tx, ty)] = 3
        if mining_timer > 20:
            add_item(world[ty][tx], tx, ty)
            world[ty][tx] = AIR
            block_damage.pop((tx, ty), None)
            mining_timer, current_mining_tile = 0, None
            player.start_attack() 
    else:
        if world[ty][tx] != AIR or not inventory[selected_slot]: return
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if 0 <= tx+dx < WORLD_W and 0 <= ty+dy < WORLD_H and world[ty+dy][tx+dx] != AIR:
                world[ty][tx] = inventory[selected_slot]['id']
                inventory[selected_slot]['count'] -= 1
                if inventory[selected_slot]['count'] <= 0: inventory[selected_slot] = None
                break

# ---------- Основной цикл ----------
running = True
while running:
    clock.tick(60)
    mx, my = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT: 
            running = False
        
        if game_state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_play.collidepoint((mx, my)):
                    game_state = "playing"
                elif btn_exit.collidepoint((mx, my)):
                    running = False
        
        elif game_state == "playing":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e: inventory_open = not inventory_open
                elif event.key == pygame.K_f: player.start_attack()
                elif (event.key == pygame.K_SPACE or event.key == pygame.K_w) and player.on_ground and not player.attacking and not inventory_open:
                    player.vy, player.on_ground = player.jump, False
                    player.anim_jump.reset()
                elif pygame.K_1 <= event.key <= pygame.K_9: selected_slot = event.key - pygame.K_1
                elif event.key == pygame.K_0: selected_slot = 9

            if event.type == pygame.MOUSEBUTTONDOWN and inventory_open:
                i_x, i_y = (SCREEN_W - INVENTORY_W) // 2, (SCREEN_H - INVENTORY_H) // 2 - 50
                if i_x <= mx < i_x + INVENTORY_W and i_y <= my < i_y + INVENTORY_H:
                    slot_idx = 10 + ((my - i_y) // SLOT_SIZE) * 10 + ((mx - i_x) // SLOT_SIZE)
                    inventory[slot_idx], inventory[selected_slot] = inventory[selected_slot], inventory[slot_idx]

            if event.type == pygame.MOUSEWHEEL: 
                selected_slot = (selected_slot - event.y) % 10

    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        if not player.attacking and not inventory_open:
            if pygame.mouse.get_pressed()[0]: modify_world(mx, my, True)
            elif pygame.mouse.get_pressed()[2]: modify_world(mx, my, False)
            else: mining_timer, current_mining_tile = 0, None

        if not inventory_open:
            player.update(pygame.key.get_pressed())
        else:
            player.anim_idle.update()

        draw_scene()
        draw_ui()

        hint_surf = font.render("A/D - ходьба, Space - прыжок, F - АТАКА, 1-0/Колесо - слот, E - Инвентарь", True, (255, 255, 255))
        hint_shadow = font.render("A/D - ходьба, Space - прыжок, F - АТАКА, 1-0/Колесо - слот, E - Инвентарь", True, (0, 0, 0))
        screen.blit(hint_shadow, (11, 11))
        screen.blit(hint_surf, (10, 10))
    
    pygame.display.flip()

pygame.quit()
sys.exit()