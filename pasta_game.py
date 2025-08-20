import os, sys, math, random, pygame

# ----------------------- Init -----------------------
pygame.init()
try:
    pygame.mixer.init()
except Exception:
    pass  # audio is optional

WIDTH, HEIGHT = 1000, 620
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Master Chef — Pasta Edition")
clock = pygame.time.Clock()

# ----------------------- Paths ----------------------
BASE = os.path.dirname(os.path.abspath(__file__))
def p(*parts): return os.path.join(BASE, *parts)

# ----------------------- Fonts/Colors ---------------
FONT_TITLE = pygame.font.Font(None, 86)
FONT_H1    = pygame.font.Font(None, 60)
FONT_BODY  = pygame.font.Font(None, 36)
FONT_SMALL = pygame.font.Font(None, 28)

WHITE  = (255, 255, 255)
BLACK  = (0, 0, 0)
GOLD   = (255, 215, 0)
SHADOW = (0, 0, 0, 120)
GLASS  = (16, 18, 24, 180)
RED    = (220, 70, 70)

# ----------------------- Helpers --------------------
def load_image(name, size=None):
    path = p("images", name)
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert_alpha()
            if size: img = pygame.transform.smoothscale(img, size)
            return img
        except Exception:
            pass
    # fallback placeholder (so game never crashes)
    w, h = size if size else (120, 90)
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    surf.fill((40, 40, 40, 230))
    pygame.draw.rect(surf, (200, 60, 60), surf.get_rect(), 3)
    txt = FONT_SMALL.render(name, True, (255, 180, 180))
    surf.blit(txt, txt.get_rect(center=(w//2, h//2)))
    return surf

class SilentSound:
    def play(self): pass

def load_sound(name):
    path = p("audio", name)
    if os.path.exists(path):
        try:
            return pygame.mixer.Sound(path)
        except Exception:
            return SilentSound()
    return SilentSound()

def start_music(filename):
    path = p("audio", filename)
    try:
        if os.path.exists(path):
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1)
    except Exception:
        pass

def draw_text_center(surf, text, y, font, color=WHITE, shadow=True):
    t = font.render(text, True, color)
    r = t.get_rect(center=(WIDTH//2, y))
    if shadow:
        sh = font.render(text, True, (0,0,0))
        screen.blit(sh, r.move(0, 2))
    screen.blit(t, r)

def glass_card(rect):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    panel.fill(GLASS)
    pygame.draw.rect(panel, (255,255,255,60), panel.get_rect(), border_radius=18)
    pygame.draw.rect(panel, (255,255,255,90), panel.get_rect(), 2, border_radius=18)
    screen.blit(panel, rect.topleft)

def draw_timer(seconds_left):
    bar_w, bar_h = 280, 16
    x, y = WIDTH - bar_w - 30, 30
    pygame.draw.rect(screen, (255,255,255), (x-2, y-2, bar_w+4, bar_h+4), 1, border_radius=8)
    fill_w = max(0, int(bar_w * (seconds_left)))
    pygame.draw.rect(screen, GOLD if seconds_left > 0.33 else RED, (x, y, fill_w, bar_h), border_radius=8)
    label = FONT_SMALL.render("Time", True, WHITE)
    screen.blit(label, (x, y-24))

def pop_star(x, y, k=1.0):
    size = int(44 * (1 + 0.15*math.sin(pygame.time.get_ticks()*0.01)))
    img = pygame.transform.smoothscale(STAR, (size, size))
    screen.blit(img, (x - size//2, y - size//2))

# --------- Image composition helpers (NEW) ----------
def compose_centered(base_img, overlay_img, size=None, overlay_scale=0.6):
    bw, bh = base_img.get_size()
    if size is None:
        size = (bw, bh)
    w, h = size
    canvas = pygame.Surface((w, h), pygame.SRCALPHA)
    base_scaled = pygame.transform.smoothscale(base_img, (w, h))
    canvas.blit(base_scaled, (0, 0))

    # scale overlay to a reasonable size relative to canvas
    k = int(min(w, h) * overlay_scale)
    ow = int(k)
    oh = int(k)
    overlay_scaled = pygame.transform.smoothscale(overlay_img, (ow, oh))
    rect = overlay_scaled.get_rect(center=(w//2, h//2))
    canvas.blit(overlay_scaled, rect.topleft)
    return canvas

def make_icon(base_img, overlay_img, out_size=(100, 100)):
    return compose_centered(base_img, overlay_img, size=out_size, overlay_scale=0.65)

# ----------------------- Assets ---------------------
BG_MENU     = load_image("bg_menu.png",  (WIDTH, HEIGHT))
BG_LEVEL    = load_image("bg_level.png", (WIDTH, HEIGHT))

# core images
BOWL        = load_image("bowl.png",       (220, 165))
POT         = load_image("pot.png",        (220, 165))
PASTA       = load_image("pasta.png",      (100, 100))
SAUCE       = load_image("sauce.png",      (100, 100))
BOILED      = load_image("boiled_veg.png", (220, 165))
BELL        = load_image("bell_pepper.png",(100, 100))
CORN        = load_image("corn.png",       (100, 100))
STAR        = load_image("star.png",       (44, 44))

# new assets requested
MIXING_BOWL = load_image("mixing_bowl.png", (220, 165))  # mixing bowl for Level 4
PLATE       = load_image("plate.png", (220, 165))        # for Level 5
GARNISH     = load_image("garnish.png", (80, 80))        # garnish icon

# Chef sprite frames (place these files in images/): chef_idle1..2, chef_chop1..2, chef_stir1..2, chef_celebrate1..2
CHEF_IDLE = [load_image("chef_idle1.png", (120, 170)), load_image("chef_idle2.png", (120,170))]
CHEF_CHOP = [load_image("chef_chop1.png", (120, 170)), load_image("chef_chop2.png", (120,170))]
CHEF_STIR = [load_image("chef_stir1.png", (120, 170)), load_image("chef_stir2.png", (120,170))]
CHEF_CELE = [load_image("chef_celebrate1.png", (120, 170)), load_image("chef_celebrate2.png", (120,170))]

# --- Composed visuals for new levels (NEW) ---
BOWL_WITH_PASTA_TARGET = compose_centered(BOWL, PASTA, size=BOWL.get_size(), overlay_scale=0.55)
ICON_BOWL_WITH_SAUCE   = make_icon(BOWL, SAUCE, out_size=(100, 100))
ICON_POT_WITH_VEG      = make_icon(POT, pygame.transform.smoothscale(BOILED, (120, 90)), out_size=(100, 100))
ICON_PLATED_PASTA      = compose_centered(PLATE, PASTA, size=(100,100), overlay_scale=0.55)
ICON_GARNISH_SMALL     = pygame.transform.smoothscale(GARNISH, (80, 80))

# sounds (optional)
SND_WIN  = load_sound("win.wav")
SND_LOSE = load_sound("lose.wav")
SND_BUBBLE = load_sound("bubble.wav")
SND_DROP = load_sound("drop.wav")
start_music("bg_music.mp3")

# ----------------------- Particles & Effects -------
class Particle:
    def __init__(self, x, y, vx, vy, life, size, color=(255,255,255)):
        self.x = x; self.y = y; self.vx = vx; self.vy = vy
        self.life = life; self.ttl = life; self.size = size; self.color = color
    def update(self, dt):
        self.ttl -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 10 * dt
        
    def draw(self, surf):
        if self.ttl <= 0: return
        a = max(0, int(255 * (self.ttl / self.life)))
        s = int(self.size * (1 + 0.2*(1 - self.ttl/self.life)))
        r = pygame.Surface((s, s), pygame.SRCALPHA)
        pygame.draw.circle(r, (*self.color, a), (s//2,s//2), s//2)
        surf.blit(r, (int(self.x - s//2), int(self.y - s//2)))
class Ingredient:
    def __init__(self, image, x, y):
        self.image = image
        self.base_y = y   # remember original y for bobbing
        self.rect = self.image.get_rect(center=(x, y))
        self.float_offset = 0

    def update(self):
        # Floating / bobbing effect using sine wave
        self.float_offset = math.sin(time.time() * 2) * 3  # bobbing range
        self.rect.centery = self.base_y + int(self.float_offset)

    def draw(self, screen):
        screen.blit(self.image, self.rect)

class BubblingPot:
    def __init__(self, rect):
        self.rect = rect
        self.particles = []
        self.timer = 0
        self.intensity = 0.0
    def set_intensity(self, v):
        self.intensity = max(0.0, min(1.0, v))
    def update(self, dt):
        self.timer += dt * (1 + self.intensity*5)
        emit_rate = 12 * self.intensity
        if emit_rate > 0:
            while self.timer > 1.0/emit_rate:
                self.timer -= 1.0/emit_rate
                px = random.uniform(self.rect.left+10, self.rect.right-10)
                py = random.uniform(self.rect.bottom-20, self.rect.bottom-5)
                vx = random.uniform(-10,10)
                vy = random.uniform(-50, -90)
                life = random.uniform(0.6, 1.4)
                size = random.uniform(4, 8)
                self.particles.append(Particle(px, py, vx, vy, life, size))
                if random.random() < 0.08:
                    SND_BUBBLE.play()
        for p in self.particles[:]:
            p.update(dt)
            if p.ttl <= 0:
                self.particles.remove(p)
    def draw(self, surf):
        clip = surf.subsurface(self.rect).copy()
        for p in self.particles:
            p.draw(clip)
        # steam ribbons
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        t = pygame.time.get_ticks()*0.002
        for i in range(3):
            ox = int(8*math.sin(t + i))
            pygame.draw.ellipse(s, (255,255,255,30), (10+ox, 10 + i*8, self.rect.width-20, 28))
        clip.blit(s, (0,0))
        surf.blit(clip, self.rect.topleft)

# ----------------------- Chef (girl) Animation -------
class Chef:
    def __init__(self, pos):
        self.x, self.y = pos
        self.state = 'idle'  # idle, chop, stir, celebrate
        self.frames = {
            'idle': CHEF_IDLE,
            'chop': CHEF_CHOP,
            'stir': CHEF_STIR,
            'celebrate': CHEF_CELE
        }
        self.idx = 0
        self.timer = 0
        self.fps = 8
        self.visible = True
        self.state_timer = 0
    def set_state(self, s, duration=None):
        if s != self.state:
            self.state = s
            self.idx = 0
            self.timer = 0
            self.state_timer = duration if duration else 0
    def update(self, dt):
        if not self.visible: return
        self.timer += dt
        frames = self.frames.get(self.state, [])
        if frames:
            interval = 1000.0 / self.fps
            if self.timer >= interval:
                self.timer = 0
                self.idx = (self.idx + 1) % len(frames)
        if self.state_timer > 0:
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.set_state('idle')
    def draw(self, surf):
        if not self.visible: return
        frames = self.frames.get(self.state, [])
        if not frames: return
        img = frames[self.idx % len(frames)]
        surf.blit(img, (self.x, self.y))

# instantiate chef & pot boiler
chef = Chef((40, HEIGHT//2 - 40))
pot_pos = (int(WIDTH*0.72)-POT.get_width()//2, int(HEIGHT*0.56)-POT.get_height()//2)
pot_rect = pygame.Rect(pot_pos[0]+12, pot_pos[1]+28, POT.get_width()-24, POT.get_height()-48)
pot_boiler = BubblingPot(pot_rect)

# ----------------------- UI Pages -------------------
def main_menu():
    t = 0
    btn_rect = pygame.Rect(0,0,260,58); btn_rect.center = (WIDTH//2, 420)
    while True:
        screen.blit(BG_MENU, (0,0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,80))
        screen.blit(overlay, (0,0))

        draw_text_center(screen, "Master Chef — Pasta Edition", 210, FONT_TITLE, GOLD)
        alpha = 150 + int(100 * (0.5 + 0.5 * math.sin(t/20)))
        subtitle = FONT_BODY.render("A clean, modern cooking challenge", True, (255,255,255))
        subtitle.set_alpha(alpha)
        screen.blit(subtitle, subtitle.get_rect(center=(WIDTH//2, 280)))

        glass_card(btn_rect.inflate(12,12))
        txt = FONT_H1.render("Start Cooking", True, WHITE)
        screen.blit(txt, txt.get_rect(center=btn_rect.center))

        for i in range(5):
            pop_star(360 + i*60, 120)

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                if btn_rect.collidepoint(e.pos):
                    return

        t += 1
        chef.update(clock.get_time())
        chef.draw(screen)
        pygame.display.flip()
        clock.tick(60)

def level_card(title, subtitle):
    screen.blit(BG_LEVEL, (0,0))
    rect = pygame.Rect(0,0, min(760, WIDTH-120), 280)
    rect.center = (WIDTH//2, HEIGHT//2)
    glass_card(rect)
    draw_text_center(screen, title, rect.top + 80, FONT_H1, GOLD)
    draw_text_center(screen, subtitle, rect.top + 150, FONT_BODY, WHITE)
    draw_text_center(screen, "Press SPACE to begin", rect.top + 210, FONT_SMALL, (230,230,230))
    pygame.display.flip()

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE: return
        chef.update(clock.get_time())
        chef.draw(screen)
        clock.tick(60)

def result_card(succeed, title_win, title_lose):
    screen.blit(BG_LEVEL, (0,0))
    rect = pygame.Rect(0,0, min(760, WIDTH-120), 260)
    rect.center = (WIDTH//2, HEIGHT//2)
    glass_card(rect)

    if succeed:
        draw_text_center(screen, f"{title_win} — 5/5", rect.top + 95, FONT_H1, GOLD)
        draw_text_center(screen, "You win!", rect.top + 160, FONT_BODY, WHITE)
        for i in range(5): screen.blit(STAR, (rect.left + 130 + i*70, rect.top + 185))
        SND_WIN.play()
        chef.set_state('celebrate', duration=1600)
    else:
        draw_text_center(screen, f"{title_lose} — 2/5", rect.top + 120, FONT_H1, RED)
        draw_text_center(screen, "Better luck next time!", rect.top + 170, FONT_BODY, WHITE)
        SND_LOSE.play()

    chef.update(clock.get_time())
    chef.draw(screen)
    pygame.display.flip()
    pygame.time.wait(1400)

# ----------------------- Core Level Loop ------------
def draw_item_box(surface, rect, img):
    box = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    box.fill((30, 30, 30, 180))
    pygame.draw.rect(box, (255, 255, 255, 80), box.get_rect(), border_radius=12)
    pygame.draw.rect(box, (255, 255, 255, 120), box.get_rect(), 2, border_radius=12)
    img_rect = img.get_rect(center=rect.center)
    surface.blit(box, rect.topleft)
    surface.blit(img, img_rect)

def play_level(level_name, instruction, targetsurf, time_limit, items, background_elements=None, pot_boiler=None):
    target_rect = targetsurf.get_rect(center=(int(WIDTH*0.72), int(HEIGHT*0.56)))
    tray_rect = pygame.Rect(40, HEIGHT-170, WIDTH-80, 120)

    objects = []
    for surf, pos in items:
        rect = pygame.Rect(pos[0], pos[1], 110, 110)
        objects.append({"surf": surf, "rect": rect, "placed": False, "scale": 1.0, 'anim': None})

    dragging = None
    offx = offy = 0
    start_ticks = pygame.time.get_ticks()
    needed = len(objects)

    local_particles = []

    while True:
        dt = clock.get_time() / 1000.0
        screen.blit(BG_LEVEL, (0,0))

        # blit background elements with slight bob
        if background_elements:
            for surf, pos in background_elements:
                bob = int(3 * math.sin(pygame.time.get_ticks()*0.002 + pos[0]))
                screen.blit(surf, (pos[0], pos[1]+bob))

        # header
        header_panel = pygame.Surface((WIDTH, 70), pygame.SRCALPHA)
        header_panel.fill((16,18,24,180))
        screen.blit(header_panel, (0,0))
        draw_text_center(screen, level_name, 38, FONT_BODY, WHITE)
        hint = FONT_SMALL.render(instruction, True, (230,230,230))
        screen.blit(hint, (28, 24))

        # timer
        secs_used = (pygame.time.get_ticks() - start_ticks) / 1000.0
        left_ratio = max(0.0, 1.0 - secs_used / float(time_limit))
        draw_timer(left_ratio)

        # pot boiler
        if pot_boiler:
            pot_boiler.set_intensity(0.6 + 0.4*(1-left_ratio))
            pot_boiler.update(dt)
            pot_boiler.draw(screen)

        # target glow
        hover = dragging is not None and target_rect.collidepoint(objects[dragging]["rect"].center)
        glow = 26 if hover else 12
        halo = pygame.Surface((target_rect.width+glow*2, target_rect.height+glow*2), pygame.SRCALPHA)
        pygame.draw.ellipse(halo, (255,255,255,40 if hover else 18), halo.get_rect())
        screen.blit(halo, (target_rect.x - glow, target_rect.y - glow))
        screen.blit(targetsurf, target_rect)

        # tray
        glass_card(tray_rect)

        # draw items
        for idx, obj in enumerate(objects):
            rect = obj['rect']
            if obj['placed']:
                draw_item_box(screen, rect, obj['surf'])
                continue
            scale_target = 1.08 if idx == dragging else 1.0
            if abs(scale_target - obj['scale']) > 0.01:
                obj['scale'] += (scale_target - obj['scale']) * 0.35
            img = pygame.transform.smoothscale(obj['surf'], (int(obj['surf'].get_width()*obj['scale']), int(obj['surf'].get_height()*obj['scale'])))
            draw_item_box(screen, rect, img)

        # update & draw local particles
        for p in local_particles[:]:
            p.update(dt)
            p.draw(screen)
            if p.ttl <= 0: local_particles.remove(p)

        # chef update/draw (reacts to actions)
        chef.update(clock.get_time())
        chef.draw(screen)

        # stars
        placed_count = sum(1 for o in objects if o['placed'])
        for i in range(placed_count): pop_star(70 + i*40, 70)

        # events
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            elif e.type == pygame.MOUSEBUTTONDOWN:
                for i in range(len(objects)-1, -1, -1):
                    if objects[i]['placed']: continue
                    if objects[i]['rect'].collidepoint(e.pos):
                        dragging = i
                        offx = objects[i]['rect'].x - e.pos[0]
                        offy = objects[i]['rect'].y - e.pos[1]
                        # when player grabs an ingredient, chef does a chopping or stirring action depending on the item
                        # simple heuristic: if 'sauce' in image name -> stir else chop
                        try:
                            if 'sauce' in objects[i]['surf'].__dict__.get('get_alpha', lambda: '')():
                                chef.set_state('stir')
                            else:
                                chef.set_state('chop')
                        except Exception:
                            chef.set_state('chop')
                        break
            elif e.type == pygame.MOUSEBUTTONUP:
                if dragging is not None:
                    if target_rect.collidepoint(objects[dragging]['rect'].center):
                        # snap + animate small placement
                        obj = objects[dragging]
                        obj['rect'].center = target_rect.center
                        obj['placed'] = True
                        # create particle burst
                        for _ in range(8):
                            vx = random.uniform(-60,60)
                            vy = random.uniform(-80,-20)
                            life = random.uniform(0.4,0.9)
                            size = random.uniform(4,8)
                            local_particles.append(Particle(obj['rect'].centerx + random.uniform(-10,10), obj['rect'].centery+10, vx, vy, life, size))
                        SND_DROP.play()
                        chef.set_state('celebrate', duration=800)
                    dragging = None
            elif e.type == pygame.MOUSEMOTION and dragging is not None:
                objects[dragging]['rect'].x = e.pos[0] + offx
                objects[dragging]['rect'].y = e.pos[1] + offy

        if left_ratio <= 0.0:
            return False
        if placed_count == needed:
            return True

        pygame.display.flip()
        clock.tick(60)

# ----------------------- Game Flow ------------------
def game():
    main_menu()

    # LEVEL 1: Boiling bell peppers + corn in POT
    level_card("Level 1 — Boil the Veggies", "Drag bell pepper & corn into the pot to boil.")
    ok = play_level(
        level_name="Boil the Veggies",
        instruction="Place both vegetables into the pot before the timer ends.",
        targetsurf=POT,
        time_limit=30,  # seconds
        items=[(BELL, (80, HEIGHT-150)), (CORN, (220, HEIGHT-150))],
        background_elements=[(POT, (int(WIDTH*0.72)-POT.get_width()//2, int(HEIGHT*0.56)-POT.get_height()//2))],
        pot_boiler=pot_boiler
    )
    result_card(ok, "Veggies boiled!", "Undercooked veggies")

    # LEVEL 2: Drag pasta into BOWL
    level_card("Level 2 — Pasta Prep", "Drag pasta into the bowl for boiling. (Pot visible for reference)")
    ok = play_level(
        level_name="Pasta Prep",
        instruction="Add pasta into the bowl.",
        targetsurf=BOWL,
        time_limit=25,
        items=[(PASTA, (120, HEIGHT-150))],
        background_elements=[(POT, (80, int(HEIGHT*0.36)))],
        pot_boiler=None
    )
    result_card(ok, "Pasta ready!", "Pasta underdone")

    # LEVEL 3: Add sauce into a bowl with pasta
    level_card("Level 3 — Sauce It Up", "Add sauce into the pasta bowl.")
    ok = play_level(
        level_name="Sauce It Up",
        instruction="Drag sauce into the bowl with pasta.",
        targetsurf=BOWL_WITH_PASTA_TARGET,
        time_limit=20,
        items=[(SAUCE, (100, HEIGHT-150))],
        background_elements=None,
        pot_boiler=None
    )
    result_card(ok, "Perfect saucing!", "Needs more sauce")

    # LEVEL 4: Mix bowl-with-sauce + pot-with-veggies into mixing bowl
    level_card("Level 4 — Final Mix", "Drag both items into the mixing bowl to combine.")
    ok = play_level(
        level_name="Final Mix",
        instruction="Drag the bowl-with-sauce and pot-with-veggies into the mixing bowl.",
        targetsurf=MIXING_BOWL,
        time_limit=30,
        items=[
            (ICON_BOWL_WITH_SAUCE, (80,  HEIGHT-150)),
            (ICON_POT_WITH_VEG,    (220, HEIGHT-150))
        ],
        background_elements=[(POT, (int(WIDTH*0.28)-POT.get_width()//2, int(HEIGHT*0.36)-POT.get_height()//2))],
        pot_boiler=None
    )
    result_card(ok, "Restaurant ready!", "Mix incomplete")
def final_slide():
    # load final background
    BG_FINAL = load_image("bg_final.png", (WIDTH, HEIGHT))
    
    # slide loop
    done = False
    while not done:
        screen.blit(BG_FINAL, (0, 0))
        draw_text_center(screen, "Yay! Your Pasta is Ready 🍝", HEIGHT//2 - 40, FONT_H1, GOLD)
        draw_text_center(screen, "Press Esc to quit or close the window.", HEIGHT//2 + 40, FONT_BODY, WHITE)
        
        # chef celebration
        chef.set_state('celebrate', duration=0)
        chef.update(clock.get_time())
        chef.draw(screen)
        
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: 
                done = True
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: 
                done = True
        clock.tick(60)
if __name__ == "__main__":
    game()
import os, sys, math, pygame

# ----------------------- Init -----------------------
pygame.init()
try:
    pygame.mixer.init()
except Exception:
    pass  # audio is optional

WIDTH, HEIGHT = 1000, 620
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Master Chef — Pasta Edition")
clock = pygame.time.Clock()
# ---------------- Final Slide ----------------
final_slide()
pygame.quit()
# ----------------------- Assets -----------------------
ASSET_DIR = "assets"
IMG_DIR = os.path.join(ASSET_DIR, "images")
AUDIO_DIR = os.path.join(ASSET_DIR, "audio")

# helper to load image
def load_img(name, scale=None):
    try:
        img = pygame.image.load(os.path.join(IMG_DIR, name)).convert_alpha()
        if scale:
            img = pygame.transform.smoothscale(img, scale)
        return img
    except:
        return pygame.Surface((50, 50))

# helper to load audio
def load_sound(name):
    try:
        return pygame.mixer.Sound(os.path.join(AUDIO_DIR, name))
    except:
        return None

# character animations (chef girl)
chef_frames = {
    "idle": [load_img("chef_idle1.png", (120, 180)), load_img("chef_idle2.png", (120, 180))],
    "chop": [load_img("chef_chop1.png", (120, 180)), load_img("chef_chop2.png", (120, 180))],
    "stir": [load_img("chef_stir1.png", (120, 180)), load_img("chef_stir2.png", (120, 180))],
    "celebrate": [load_img("chef_celebrate.png", (120, 180))]
}

class Chef:
    def __init__(self, pos):
        self.pos = pos
        self.action = "idle"
        self.frame_index = 0
        self.timer = 0
        self.frame_rate = 300

    def set_action(self, action):
        if action != self.action:
            self.action = action
            self.frame_index = 0
            self.timer = 0

    def update(self, dt):
        self.timer += dt
        frames = chef_frames.get(self.action, [])
        if frames:
            if self.timer > self.frame_rate:
                self.frame_index = (self.frame_index + 1) % len(frames)
                self.timer = 0

    def draw(self, surface):
        frames = chef_frames.get(self.action, [])
        if frames:
            frame = frames[self.frame_index]
            surface.blit(frame, self.pos)

# particle effect for sparkles / steam
class Particle:
    def __init__(self, pos, vel, lifetime, color):
        self.x, self.y = pos
        self.vx, self.vy = vel
        self.life = lifetime
        self.color = color

    def update(self, dt):
        self.x += self.vx * dt / 16
        self.y += self.vy * dt / 16
        self.life -= dt

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 4)

# ----------------------- Game State -----------------------
chef = Chef((100, 350))
particles = []
current_level = 1
level_transition = False
transition_alpha = 0

# sounds
chop_snd = load_sound("chop.wav")
stir_snd = load_sound("stir.wav")
success_snd = load_sound("success.wav")

font = pygame.font.SysFont("Arial", 28)

# ----------------------- Main Loop -----------------------
running = True
while running:
    dt = clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                current_level = 1
                chef.set_action("chop")
                if chop_snd: chop_snd.play()
            elif event.key == pygame.K_2:
                current_level = 2
                chef.set_action("stir")
                if stir_snd: stir_snd.play()
            elif event.key == pygame.K_3:
                current_level = 3
                chef.set_action("idle")
                # steam effect
                for i in range(10):
                    particles.append(Particle((500, 300), (0, -0.1*i), 2000, (200,200,200)))
            elif event.key == pygame.K_4:
                current_level = 4
                chef.set_action("celebrate")
                if success_snd: success_snd.play()
                # sparkle effect
                for i in range(20):
                    particles.append(Particle((700, 350), (math.cos(i)*0.2, math.sin(i)*0.2), 1500, (255, 255, 100)))

    # update
    chef.update(dt)
    for p in particles[:]:
        p.update(dt)
        if p.life <= 0:
            particles.remove(p)

    # draw
    screen.fill((245, 230, 210))
    chef.draw(screen)
    for p in particles:
        p.draw(screen)

    # level text
    txt = font.render(f"Level {current_level}", True, (50, 50, 50))
    screen.blit(txt, (20, 20))

    pygame.display.flip()

pygame.quit()
sys.exit()
