import pygame
import sys
import random
import math
import os

# [ДОБАВЛЕНО AI] Исправление пути, чтобы игра искала картинки в своей папке
os.chdir(os.path.dirname(os.path.abspath(__file__)))

pygame.init()

# ---------- Константы и Экран ---------- 
TILE = 32
SCREEN_W, SCREEN_H = 1550, 800
WORLD_W, WORLD_H = 100, 60
AIR, DIRT, GRASS, STONE, WOOD, LEAVES = 0, 1, 2, 3, 4, 5
WORKBENCH, PLANKS, STICK, WOOD_PICKAXE, STONE_PICKAXE, CHEST = 6, 7, 8, 9, 10, 11

SLOT_SIZE = 56
TOOLBAR_W = SLOT_SIZE * 10
INVENTORY_W, INVENTORY_H = SLOT_SIZE * 10, SLOT_SIZE * 5

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.SCALED)
pygame.display.set_caption("2D Minecraft кам")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 20)
small_font = pygame.font.SysFont("Arial", 18, bold=True)
popup_font = pygame.font.SysFont("Arial", 20, bold=True)
menu_font = pygame.font.SysFont("Arial", 80, bold=True)
btn_font = pygame.font.SysFont("Arial", 40)
craft_font = pygame.font.SysFont("Arial", 24, bold=True)

# ---------- Функции безопасной загрузки ----------
def load_img(filename, size=(TILE, TILE), fallback_color=(255, 0, 255)):
    if os.path.exists(filename):
        try:
            return pygame.transform.scale(pygame.image.load(filename).convert_alpha(), size)
        except:
            pass
    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill(fallback_color)
    pygame.draw.rect(surf, (0, 0, 0), (0, 0, size[0], size[1]), 2)
    return surf

# [ДОБАВЛЕНО AI] Функция для UI, которая обрезает прозрачные края
def load_ui_img(filename, size, fallback_color):
    if os.path.exists(filename):
        try:
            img = pygame.image.load(filename).convert_alpha()
            rect = img.get_bounding_rect() # Находим реальные границы картинки
            if rect.width > 0 and rect.height > 0:
                img = img.subsurface(rect) # Обрезаем пустоту
            return pygame.transform.scale(img, size)
        except:
            pass
    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill(fallback_color)
    pygame.draw.rect(surf, (0, 0, 0), (0, 0, size[0], size[1]), 2)
    return surf

# ---------- Загрузка текстур ---------- 
TEX_SKY = pygame.Surface((TILE, TILE)); TEX_SKY.fill((110, 170, 230))
TEX_CLOUD = pygame.Surface((TILE, TILE)); TEX_CLOUD.fill((255, 255, 255))
TEX_SUN = pygame.Surface((TILE, TILE)); TEX_SUN.fill((255, 255, 0))

TEX_GRASS  = pygame.transform.scale(pygame.image.load("трова.png").convert_alpha(), (TILE, TILE))
TEX_DIRT   = pygame.transform.scale(pygame.image.load("земля.png").convert_alpha(), (TILE, TILE))
TEX_STONE  = pygame.transform.scale(pygame.image.load("kamen.png").convert_alpha(), (TILE, TILE))
TEX_WOOD   = pygame.transform.scale(pygame.image.load("derevoebanoe.png").convert_alpha(), (TILE, TILE))
TEX_LEAVES = pygame.transform.scale(pygame.image.load("listva1.png").convert_alpha(), (TILE, TILE))

TEX_CRACK1 = pygame.transform.scale(pygame.image.load("treshina1.png").convert_alpha(), (TILE, TILE))
TEX_CRACK2 = pygame.transform.scale(pygame.image.load("treshina2.png").convert_alpha(), (TILE, TILE))
TEX_CRACK3 = pygame.transform.scale(pygame.image.load("treshina3.png").convert_alpha(), (TILE, TILE))
CRACK_TEXTURES = {1: TEX_CRACK1, 2: TEX_CRACK2, 3: TEX_CRACK3}

# [ДОБАВЛЕНО AI] Загрузка новых блоков
TEX_WORKBENCH = load_img("workbench.png", fallback_color=(150, 75, 0))
TEX_PLANKS    = load_img("doski.png", fallback_color=(200, 150, 100))
TEX_STICK     = load_img("palca.png", fallback_color=(139, 69, 19))
TEX_WOOD_PICK = load_img("pickaxe_wood.png", fallback_color=(180, 120, 50))
TEX_STONE_PICK= load_img("pickaxe_stone.png", fallback_color=(120, 120, 120))
TEX_CHEST     = load_img("chest.png", fallback_color=(200, 100, 0))

TEX_BG_DIRT  = load_img("bg_dirt.png", fallback_color=(60, 40, 20))
TEX_BG_STONE = load_img("bg_stone.png", fallback_color=(40, 40, 40))

# [ДОБАВЛЕНО AI] Нарезка слотов тулбара
def load_slots(filename, count, size):
    if os.path.exists(filename):
        img = pygame.image.load(filename).convert_alpha()
        if img.get_width() > count * 20: 
            w = img.get_width() // count
            h = img.get_height()
            return [pygame.transform.scale(img.subsurface((i * w, 0, w, h)), size) for i in range(count)]
        else:
            return [pygame.transform.scale(img, size)] * count
    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill((80, 80, 80))
    pygame.draw.rect(surf, (0, 0, 0), (0, 0, size[0], size[1]), 2)
    return [surf] * count

SLOT_IMAGES = load_slots("toolbar_slots.png", 10, (SLOT_SIZE, SLOT_SIZE))
TEX_SLOT_SELECT = load_ui_img("selected_slot.png", size=(SLOT_SIZE, SLOT_SIZE), fallback_color=(255, 255, 255))

BLOCK_TEXTURES = {
    GRASS: TEX_GRASS, DIRT: TEX_DIRT, STONE: TEX_STONE, WOOD: TEX_WOOD, LEAVES: TEX_LEAVES,
    WORKBENCH: TEX_WORKBENCH, PLANKS: TEX_PLANKS, STICK: TEX_STICK, 
    WOOD_PICKAXE: TEX_WOOD_PICK, STONE_PICKAXE: TEX_STONE_PICK, CHEST: TEX_CHEST
}
BLOCK_NAMES = {
    GRASS: "Трава", DIRT: "Земля", STONE: "Камень", WOOD: "Дерево", LEAVES: "Листва",
    WORKBENCH: "Верстак", PLANKS: "Доски", STICK: "Палка", 
    WOOD_PICKAXE: "Деревянная кирка", STONE_PICKAXE: "Каменная кирка", CHEST: "Сундук"
}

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

crafting_open = False
CRAFT_RECIPES = {
    PLANKS: {WOOD: 1},
    STICK: {PLANKS: 1},
    WORKBENCH: {PLANKS: 4},
    CHEST: {PLANKS: 8},
    WOOD_PICKAXE: {PLANKS: 3, STICK: 2},
    STONE_PICKAXE: {STONE: 3, STICK: 2}
}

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

# Спавн верстака
wb_x = int(start_x // TILE) + 2
if 0 <= wb_x < WORLD_W:
    wb_y = surface_heights[wb_x]
    world[wb_y][wb_x] = WORKBENCH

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
            if world[ty][tx] == AIR:
                if ty > surface_heights[tx] + 2:
                    screen.blit(TEX_BG_STONE, (tx * TILE - cam_x, ty * TILE - cam_y))
                elif ty > surface_heights[tx]:
                    screen.blit(TEX_BG_DIRT, (tx * TILE - cam_x, ty * TILE - cam_y))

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
    t_x, t_y = (SCREEN_W - TOOLBAR_W) // 2, SCREEN_H - SLOT_SIZE - 10
    
    # Рисуем темную подложку под тулбар
    pygame.draw.rect(screen, (30, 30, 30), (t_x - 6, t_y - 6, TOOLBAR_W + 12, SLOT_SIZE + 12), border_radius=5)
    pygame.draw.rect(screen, (150, 150, 150), (t_x - 6, t_y - 6, TOOLBAR_W + 12, SLOT_SIZE + 12), 2, border_radius=5)

    # 1. Рисуем 10 слотов
    for i in range(10):
        screen.blit(SLOT_IMAGES[i], (t_x + i * SLOT_SIZE, t_y))

    # 2. Рисуем выделенный слот (ТЕПЕРЬ ДО ПРЕДМЕТОВ, чтобы он был на фоне)
    screen.blit(TEX_SLOT_SELECT, (t_x + selected_slot * SLOT_SIZE, t_y))

    # 3. Рисуем предметы (ПОВЕРХ ВЫДЕЛЕНИЯ)
    for i in range(10):
        item = inventory[i]
        if item:
            x, y = t_x + i * SLOT_SIZE, t_y
            icon = pygame.transform.scale(BLOCK_TEXTURES[item['id']], (42, 42))
            screen.blit(icon, (x + 7, y + 7))
            if item['count'] > 1:
                txt = small_font.render(str(item['count']), True, (255, 255, 255))
                shd = small_font.render(str(item['count']), True, (0, 0, 0))
                screen.blit(shd, (x + SLOT_SIZE - txt.get_width() - 3, y + SLOT_SIZE - txt.get_height() - 1))
                screen.blit(txt, (x + SLOT_SIZE - txt.get_width() - 4, y + SLOT_SIZE - txt.get_height() - 2))

    if inventory_open: 
        i_x, i_y = (SCREEN_W - INVENTORY_W) // 2, (SCREEN_H - INVENTORY_H) // 2 - 50
        pygame.draw.rect(screen, (30, 30, 30), (i_x - 10, i_y - 10, INVENTORY_W + 20, INVENTORY_H + 20))
        pygame.draw.rect(screen, (150, 150, 150), (i_x - 10, i_y - 10, INVENTORY_W + 20, INVENTORY_H + 20), 2)
        
        for i in range(10, 50):
            x = i_x + ((i - 10) % 10) * SLOT_SIZE
            y = i_y + ((i - 10) // 10) * SLOT_SIZE
            pygame.draw.rect(screen, (80, 80, 80), (x, y, SLOT_SIZE, SLOT_SIZE))
            pygame.draw.rect(screen, (150, 150, 150), (x, y, SLOT_SIZE, SLOT_SIZE), 2)
            
            item = inventory[i]
            if item:
                icon = pygame.transform.scale(BLOCK_TEXTURES[item['id']], (42, 42))
                screen.blit(icon, (x + 7, y + 7))
                if item['count'] > 1:
                    txt = small_font.render(str(item['count']), True, (255, 255, 255))
                    screen.blit(txt, (x + SLOT_SIZE - txt.get_width() - 4, y + SLOT_SIZE - txt.get_height() - 2))

    if crafting_open: 
        c_w, c_h = 400, 500
        c_x, c_y = (SCREEN_W - c_w) // 2, (SCREEN_H - c_h) // 2
        pygame.draw.rect(screen, (50, 50, 50), (c_x, c_y, c_w, c_h), border_radius=10)
        pygame.draw.rect(screen, (200, 200, 200), (c_x, c_y, c_w, c_h), 3, border_radius=10)
        
        title = craft_font.render("КРАФТ", True, (255, 255, 255))
        screen.blit(title, (c_x + c_w//2 - title.get_width()//2, c_y + 20))

        y_offset = c_y + 70
        mx, my = pygame.mouse.get_pos()
        
        for result_id, ingredients in CRAFT_RECIPES.items():
            can_craft = True
            for req_id, req_count in ingredients.items():
                total = sum(inv['count'] for inv in inventory if inv and inv['id'] == req_id)
                if total < req_count:
                    can_craft = False
                    break

            rect = pygame.Rect(c_x + 20, y_offset, c_w - 40, 50)
            color = (100, 200, 100) if can_craft else (100, 100, 100)
            if rect.collidepoint((mx, my)) and can_craft: color = (120, 255, 120)
            
            pygame.draw.rect(screen, color, rect, border_radius=5)
            
            icon = pygame.transform.scale(BLOCK_TEXTURES[result_id], (32, 32))
            screen.blit(icon, (c_x + 30, y_offset + 9))
            
            amount_str = " x4" if result_id in (PLANKS, STICK) else ""
            txt = small_font.render(BLOCK_NAMES[result_id] + amount_str, True, (0, 0, 0))  
            screen.blit(txt, (c_x + 70, y_offset + 15))
            
            ing_text = ", ".join([f"{BLOCK_NAMES[i]}:{c}" for i, c in ingredients.items()])
            ing_txt_surf = small_font.render(ing_text, True, (50, 50, 50))
            screen.blit(ing_txt_surf, (c_x + c_w - ing_txt_surf.get_width() - 20, y_offset + 15))

            y_offset += 60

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
    global mining_timer, current_mining_tile, crafting_open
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
        if world[ty][tx] == WORKBENCH:
            crafting_open = True
            return

        if world[ty][tx] != AIR or not inventory[selected_slot]: return
        
        # [ДОБАВЛЕНО] Запрещаем ставить палки и инструменты как блоки
        if inventory[selected_slot]['id'] in (STICK, WOOD_PICKAXE, STONE_PICKAXE):
            return
            
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            if 0 <= tx+dx < WORLD_W and 0 <= ty+dy < WORLD_H and world[ty+dy][tx+dx] != AIR:
                world[ty][tx] = inventory[selected_slot]['id']
                inventory[selected_slot]['count'] -= 1
                if inventory[selected_slot]['count'] <= 0: inventory[selected_slot] = None
                break

def craft_item(result_id):
    ingredients = CRAFT_RECIPES[result_id]
    for req_id, req_count in ingredients.items():
        total = sum(inv['count'] for inv in inventory if inv and inv['id'] == req_id)
        if total < req_count: return False
            
    for req_id, req_count in ingredients.items():
        to_remove = req_count
        for i in range(50):
            if inventory[i] and inventory[i]['id'] == req_id:
                if inventory[i]['count'] >= to_remove:
                    inventory[i]['count'] -= to_remove
                    if inventory[i]['count'] == 0: inventory[i] = None
                    break
                else:
                    to_remove -= inventory[i]['count']
                    inventory[i] = None

    # [ИЗМЕНЕНО] Добавление результата с учетом количества (4 доски или 4 палки)
    amount = 4 if result_id in (PLANKS, STICK) else 1
    
    for _ in range(amount):
        for i in range(50):
            if inventory[i] and inventory[i]['id'] == result_id and inventory[i]['count'] < 64:
                inventory[i]['count'] += 1
                break
        else:
            for i in range(50):
                if not inventory[i]:
                    inventory[i] = {'id': result_id, 'count': 1}
                    break
    return True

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
                elif event.key == pygame.K_c: crafting_open = not crafting_open 
                elif event.key == pygame.K_f: player.start_attack()
                elif (event.key == pygame.K_SPACE or event.key == pygame.K_w) and player.on_ground and not player.attacking and not inventory_open and not crafting_open:
                    player.vy, player.on_ground = player.jump, False
                    player.anim_jump.reset()
                elif pygame.K_1 <= event.key <= pygame.K_9: selected_slot = event.key - pygame.K_1
                elif event.key == pygame.K_0: selected_slot = 9
                
                if event.key == pygame.K_ESCAPE and crafting_open: 
                    crafting_open = False

            if event.type == pygame.MOUSEBUTTONDOWN and inventory_open:
                i_x, i_y = (SCREEN_W - INVENTORY_W) // 2, (SCREEN_H - INVENTORY_H) // 2 - 50
                if i_x <= mx < i_x + INVENTORY_W and i_y <= my < i_y + INVENTORY_H:
                    slot_idx = 10 + ((my - i_y) // SLOT_SIZE) * 10 + ((mx - i_x) // SLOT_SIZE)
                    inventory[slot_idx], inventory[selected_slot] = inventory[selected_slot], inventory[slot_idx]

            if event.type == pygame.MOUSEBUTTONDOWN and crafting_open and event.button == 1: 
                c_w, c_h = 400, 500
                c_x, c_y = (SCREEN_W - c_w) // 2, (SCREEN_H - c_h) // 2
                y_offset = c_y + 70
                for result_id in CRAFT_RECIPES.keys():
                    rect = pygame.Rect(c_x + 20, y_offset, c_w - 40, 50)
                    if rect.collidepoint((mx, my)):
                        craft_item(result_id)
                        break
                    y_offset += 60

            if event.type == pygame.MOUSEWHEEL and not crafting_open: 
                selected_slot = (selected_slot - event.y) % 10

    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        if not player.attacking and not inventory_open and not crafting_open:
            if pygame.mouse.get_pressed()[0]: modify_world(mx, my, True)
            elif pygame.mouse.get_pressed()[2]: modify_world(mx, my, False)
            else: mining_timer, current_mining_tile = 0, None

        if not inventory_open and not crafting_open:
            player.update(pygame.key.get_pressed())
        else:
            player.anim_idle.update()

        draw_scene()
        draw_ui()

        hint_text = "A/D - ходьба, Space - прыжок, F - АТАКА, C - Крафт, E - Инвентарь"
        hint_surf = font.render(hint_text, True, (255, 255, 255))
        hint_shadow = font.render(hint_text, True, (0, 0, 0))
        screen.blit(hint_shadow, (11, 11))
        screen.blit(hint_surf, (10, 10))
    
    pygame.display.flip()

pygame.quit()
sys.exit()