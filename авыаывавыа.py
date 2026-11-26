import math
import random
import turtle
import urllib.parse
import webbrowser


MAX_BLOOD_DECALS = 100
MAX_PARTICLES = 90
INITIAL_BANK = 6_000_000
SKIBIDI_YT_URL = "https://www.youtube.com/results?search_query=" + urllib.parse.quote("skibidi toilet")


class Wall3D:
    def __init__(self, x, y, w, h, height=30, top_color="#2a0d47", side_color="#140524", edge_color="#ff2a85"):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.height = height
        self.top_color = top_color
        self.side_color = side_color
        self.edge_color = edge_color


class Pickup:
    def __init__(self, x, y, kind, mag_size=0, angle=None):
        self.x = x
        self.y = y
        self.kind = kind
        self.mag_size = mag_size
        self.ammo = mag_size
        self.angle = random.uniform(-0.65, 0.65) if angle is None else angle
        self.color = {
            "awp": "#00ff9c",
            "katana": "#ff00aa",
            "shotgun": "#ff5e3a",
            "uzi": "#00f0ff",
            "revolver": "#ffaa00",
            "pipe": "#b8c4d0",
            "axe": "#ff3344",
        }.get(kind, "#ffe600")


class GrannyNPC:
    """Прохожая бабушка с варениками."""

    def __init__(self, x, y, patrol_ang=0.0):
        self.x = x
        self.y = y
        self.angle = patrol_ang
        self.has_vareniki = True
        self.eat_cooldown = 0.0


class GoatNPC:
    """Козёл с рогами, туловищем и ногами — толкается, но не убивает."""

    def __init__(self, x, y, angle=0.0):
        self.x = x
        self.y = y
        self.angle = angle
        self.bump_cd = 0.0
        self.walk_phase = random.uniform(0.0, math.tau)


class Enemy:
    def __init__(self, x, y, angle=0.0, role="skibidi67", drop_kind=None):
        self.x = x
        self.y = y
        self.angle = angle
        self.role = role  # "skibidi67" | "rusher" | "shooter" | "boss"
        self.alive = True
        self.cooldown = random.uniform(0.55, 1.15)
        self.patrol_dir = random.choice([-1.0, 1.0])
        self.skibidi_phase = random.uniform(0.0, math.tau)
        self.color = {
            "boss": "#ff0055",
            "shooter": "#ff5500",
            "rusher": "#ff9900",
            "skibidi67": "#00f0ff",
        }.get(role, "#00f0ff")
        self.drop_kind = drop_kind or random.choice(["awp", "katana", "shotgun", "uzi", "revolver", "axe"])


class Projectile:
    """Насвай / говно от скибиди-толчков 67 — парируется ТОЛЬКО английской 'F'."""

    def __init__(self, x, y, angle, speed, from_player=False, parried=False, kind="nasvay_poop"):
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.from_player = from_player
        self.parried = parried
        self.kind = kind
        self.life = 1.8


class Particle:
    def __init__(self, x, y, vx, vy, color, life=0.3, size=5):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.size = size


class BloodDecal:
    def __init__(self, x, y, angle=0.0, kind="floor", size=10.0, color="#c9002b", wall_ref=None):
        self.x = x
        self.y = y
        self.angle = angle
        self.kind = kind
        self.size = size
        self.color = color
        self.wall_ref = wall_ref


WEAPON_SPECS = {
    "fist": {"type": "melee", "cd": 0.18, "reach": 44, "arc": 1.1, "shake": 4.0, "color": "#ffe600", "label": "FIST"},
    "pipe": {"type": "melee", "cd": 0.22, "reach": 50, "arc": 1.2, "shake": 6.0, "color": "#b8c4d0", "label": "PIPE"},
    "axe": {"type": "melee", "cd": 0.30, "reach": 58, "arc": 1.4, "shake": 9.0, "color": "#ff3344", "label": "AXE"},
    "katana": {"type": "melee", "cd": 0.15, "reach": 70, "arc": 1.8, "shake": 7.5, "color": "#ff00aa", "label": "KATANA"},
    "revolver": {"type": "gun", "mag": 6, "cd": 0.24, "reload": 0.7, "shake": 7.0, "color": "#ffaa00", "label": "REVOLVER"},
    "shotgun": {"type": "gun", "mag": 6, "cd": 0.36, "reload": 0.85, "shake": 9.0, "color": "#ff5e3a", "label": "SHOTGUN"},
    "uzi": {"type": "gun", "mag": 30, "cd": 0.08, "reload": 0.75, "shake": 3.0, "color": "#00f0ff", "label": "UZI"},
    "awp": {"type": "gun", "mag": 5, "cd": 0.48, "reload": 0.95, "shake": 11.0, "color": "#00ff9c", "label": "AWP"},
}

BLOOD_COLORS = ["#9e001c", "#c9002b", "#ff003c", "#730014"]
STYLE_RANKS = ["D", "C", "B", "A", "S", "SS", "SSS", "ULTRAKILL"]
STARS = [
    (-450, 260, 3), (-320, 190, 2), (-190, 290, 4), (-60, 220, 2), (85, 280, 3),
    (220, 210, 2), (370, 275, 4), (-410, -140, 2), (-250, -240, 3), (-90, -180, 2),
    (110, -250, 3), (275, -170, 2), (430, -230, 4), (-360, 40, 2), (395, 55, 3),
]


def build_level(idx):
    levels = []

    # СЕКТОР 1: SPACE VICE 14888
    w1 = [
        Wall3D(-560, -380, 1120, 32, 32, "#320c54", "#170529", "#ff00aa"),
        Wall3D(-560, 348, 1120, 32, 32, "#320c54", "#170529", "#ff00aa"),
        Wall3D(-560, -348, 32, 696, 32, "#320c54", "#170529", "#ff00aa"),
        Wall3D(528, -348, 32, 696, 32, "#320c54", "#170529", "#ff00aa"),
        Wall3D(-240, -140, 150, 28, 26, "#14335c", "#081629", "#00f0ff"),
        Wall3D(110, -140, 150, 28, 26, "#14335c", "#081629", "#00f0ff"),
        Wall3D(-240, 120, 150, 28, 26, "#14335c", "#081629", "#00f0ff"),
        Wall3D(110, 120, 150, 28, 26, "#14335c", "#081629", "#00f0ff"),
    ]
    e1 = [
        Enemy(-80, -210, 0.0, "skibidi67", "awp"),
        Enemy(90, -220, math.pi, "skibidi67", "shotgun"),
        Enemy(140, 180, math.pi, "skibidi67", "uzi"),
        Enemy(-190, 200, 0.0, "rusher", "katana"),
        Enemy(230, -190, math.pi, "shooter", "revolver"),
        Enemy(390, 0, math.pi, "boss", "awp"),
    ]
    p1 = [
        Pickup(-340, 65, "katana", angle=0.3),
        Pickup(-340, -65, "awp", 5, angle=-0.3),
        Pickup(0, -245, "shotgun", 6, angle=0.15),
        Pickup(0, 245, "uzi", 30, angle=-0.2),
    ]
    g1 = [GrannyNPC(-260, -240, 0.0), GrannyNPC(260, 240, math.pi)]
    goats1 = [GoatNPC(-140, 40, 0.4), GoatNPC(190, -40, 2.2)]
    levels.append(("01 // SPACE VICE 14888", "#0b041c", "#240b3d", w1, e1, p1, g1, goats1, (-420, 0)))

    # СЕКТОР 2: ORBITAL SKIBIDI 67 PORT
    w2 = [
        Wall3D(-620, -420, 1240, 32, 34, "#122e54", "#081426", "#00f0ff"),
        Wall3D(-620, 388, 1240, 32, 34, "#122e54", "#081426", "#00f0ff"),
        Wall3D(-620, -388, 32, 776, 34, "#122e54", "#081426", "#00f0ff"),
        Wall3D(588, -388, 32, 776, 34, "#122e54", "#081426", "#00f0ff"),
        Wall3D(-320, -210, 36, 170, 28, "#3d1638", "#1c0819", "#ff2a85"),
        Wall3D(-110, 40, 210, 36, 28, "#3d1638", "#1c0819", "#ff2a85"),
        Wall3D(190, -220, 36, 180, 28, "#3d1638", "#1c0819", "#ff2a85"),
        Wall3D(190, 75, 36, 175, 28, "#3d1638", "#1c0819", "#ff2a85"),
    ]
    e2 = [
        Enemy(-170, -250, 0.0, "skibidi67", "axe"),
        Enemy(-170, 240, 0.0, "skibidi67", "katana"),
        Enemy(90, -140, math.pi, "skibidi67", "revolver"),
        Enemy(120, 160, math.pi, "skibidi67", "awp"),
        Enemy(310, -150, math.pi, "shooter", "shotgun"),
        Enemy(310, 160, math.pi, "rusher", "uzi"),
        Enemy(470, 0, math.pi, "boss", "katana"),
    ]
    p2 = [Pickup(-430, -110, "axe", angle=0.4), Pickup(-430, 110, "awp", 5, angle=-0.3)]
    g2 = [GrannyNPC(-300, 220, 0.0), GrannyNPC(360, -240, math.pi)]
    goats2 = [GoatNPC(-60, -80, 1.1), GoatNPC(240, 60, -1.5)]
    levels.append(("02 // ORBITAL SKIBIDI 67", "#07091f", "#132045", w2, e2, p2, g2, goats2, (-500, 0)))

    # СЕКТОР 3: SANTA SIM-SIM-SIM COSMOS
    w3 = [
        Wall3D(-640, -420, 1280, 32, 36, "#420e3f", "#1f051d", "#ff00aa"),
        Wall3D(-640, 388, 1280, 32, 36, "#420e3f", "#1f051d", "#ff00aa"),
        Wall3D(-640, -388, 32, 776, 36, "#420e3f", "#1f051d", "#ff00aa"),
        Wall3D(608, -388, 32, 776, 36, "#420e3f", "#1f051d", "#ff00aa"),
        Wall3D(-310, -170, 165, 30, 28, "#2b134d", "#130724", "#ffe600"),
        Wall3D(-310, 150, 165, 30, 28, "#2b134d", "#130724", "#ffe600"),
        Wall3D(260, -120, 130, 240, 32, "#4d0e2e", "#240515", "#00ff9c"),
    ]
    e3 = [
        Enemy(-210, -260, 0.0, "skibidi67", "katana"),
        Enemy(-210, 260, 0.0, "skibidi67", "axe"),
        Enemy(95, -150, math.pi, "skibidi67", "revolver"),
        Enemy(95, 150, math.pi, "skibidi67", "awp"),
        Enemy(430, -150, math.pi, "shooter", "uzi"),
        Enemy(485, 0, math.pi, "boss", "awp"),
    ]
    p3 = [Pickup(-470, 0, "awp", 5, angle=0.1), Pickup(-140, 0, "katana", angle=-0.4)]
    g3 = [GrannyNPC(-360, -220, 0.0), GrannyNPC(160, 220, math.pi)]
    goats3 = [GoatNPC(-180, 0, 0.2), GoatNPC(140, 0, 3.0)]
    levels.append(("03 // SANTA COSMOS SIM-SIM-SIM", "#09041a", "#2b0b3d", w3, e3, p3, g3, goats3, (-540, 0)))

    return levels[idx % len(levels)]


class UltraHotlineSpaceSimGame:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.title("PATCH 4.0 // ULTRA-HOTLINE 67: SPACE SIM-SIM-SIM (14888 GTA 6 EDITION)")
        self.screen.setup(width=1080, height=740)
        self.screen.bgcolor("#060212")
        self.screen.tracer(0, 0)

        self.canvas = self.screen.getcanvas()
        self.root = self.canvas.winfo_toplevel()
        self.canvas.focus_set()

        self.pen = turtle.Turtle(visible=False)
        self.pen.speed(0)
        self.pen.hideturtle()

        self.is_fullscreen = False
        self.show_santa_note = False
        self.santa_note_text = (
            "ЗАПИСКА ДЕДУ МОРОЗУ:\n"
            "Дорогой Дед Мороз, пусть в симуляторе симулятора жизни\n"
            "всегда будет 6 лямов, парирование на F без лагов,\n"
            "вкусные вареники у бабушек и добрые козлы!"
        )
        self._skibidi_yt_triggered = False

        self.held_actions = set()
        self.mouse_screen_x = 0.0
        self.mouse_screen_y = 0.0
        self.mouse_down = False

        self.fire_cooldown = 0.0
        self.reload_timer = 0.0
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0

        self.knock_vx = 0.0
        self.knock_vy = 0.0

        self.parry_window = 0.0
        self.parry_flash_timer = 0.0
        self.finisher_anim = 0.0
        self.poop_cooldown = 0.0
        self.vareniki_toast_timer = 0.0
        self.action_banner = ""

        self.combo_count = 0
        self.combo_timer = 0.0
        self.style_points = 0
        self.sim_life_pct = 100

        self.level_idx = 0
        self.state = "playing"  # "playing" | "dead" | "transition" | "victory"
        self.transition_timer = 0.0
        self.transition_duration = 1.35
        self.next_level_idx = 0

        self.bank_6m = INITIAL_BANK
        self.dance_phase = 0.0
        self._prev_stomp_sign = 0
        self.beat_pulse = 0.0
        self.stomp_x = 0.0
        self.stomp_y = 0.0
        self.stomp_vx = 0.0
        self.stomp_vy = 0.0

        self.shake = 0.0
        self.shake_x = 0.0
        self.shake_y = 0.0
        self.cam_x = 0.0
        self.cam_y = 0.0

        self.px = 0.0
        self.py = 0.0
        self.p_angle = 0.0
        self.weapon = "katana"
        self.mag_size = 0
        self.ammo = 0
        self.melee_anim = 0.0
        self.melee_angle = 0.0
        self.melee_weapon = "fist"

        self.level_title = ""
        self.floor_color = "#0b041c"
        self.grid_color = "#240b3d"
        self.walls = []
        self.enemies = []
        self.pickups = []
        self.grannies = []
        self.goats = []
        self.projectiles = []
        self.particles = []
        self.blood_decals = []

        self._bind_events()
        self.load_level(0)
        self._last_ms = self.root.tk.call("clock", "milliseconds")
        self._loop()

    def _is_melee(self, kind):
        return WEAPON_SPECS.get(kind, {}).get("type") == "melee"

    def _style_rank(self):
        return STYLE_RANKS[min(len(STYLE_RANKS) - 1, self.style_points // 400)]

    def _set_fullscreen(self, enable):
        self.is_fullscreen = bool(enable)
        try:
            self.root.attributes("-fullscreen", self.is_fullscreen)
        except Exception:
            pass

    def _trigger_skibidi_death_f11(self):
        """При смерти от скибиди-туалета открывает F11 и видео/поиск по скибиди на YouTube."""
        self._set_fullscreen(True)
        if not self._skibidi_yt_triggered:
            self._skibidi_yt_triggered = True
            try:
                webbrowser.open(SKIBIDI_YT_URL, new=2)
            except Exception:
                pass

    def _map_move_action(self, event):
        ks = (event.keysym or "").lower()
        ch = (event.char or "").lower()
        kc = getattr(event, "keycode", 0)

        if ks in ("up", "w", "cyrillic_tse") or ch in ("w", "ц") or kc in (87, 38):
            return "up"
        if ks in ("down", "s", "cyrillic_yeru") or ch in ("s", "ы") or kc in (83, 40):
            return "down"
        if ks in ("left", "a", "cyrillic_ef") or ch in ("a", "ф") or kc in (65, 37):
            return "left"
        if ks in ("right", "d", "cyrillic_ve") or ch in ("d", "в") or kc in (68, 39):
            return "right"
        return None

    def _is_strict_english_f(self, event):
        """Строго английская клавиша 'f' / 'F'."""
        ks = event.keysym or ""
        ch = event.char or ""
        kc = getattr(event, "keycode", 0)
        return ks in ("f", "F") or ch in ("f", "F") or kc == 70

    def _bind_events(self):
        self.root.bind("<KeyPress>", self._on_key_down, add="+")
        self.root.bind("<KeyRelease>", self._on_key_up, add="+")
        self.canvas.bind("<Motion>", self._on_mouse_move, add="+")
        self.canvas.bind("<ButtonPress-1>", self._on_lmb_down, add="+")
        self.canvas.bind("<ButtonRelease-1>", self._on_lmb_up, add="+")
        self.canvas.bind("<ButtonPress-3>", self._on_rmb_down, add="+")

    def _on_key_down(self, event):
        self.canvas.focus_set()

        if event.keysym == "F11":
            self._set_fullscreen(not self.is_fullscreen)
            return

        # Строго английская F — парирование в реальном времени
        if self._is_strict_english_f(event):
            self._trigger_parry_f()
            return

        ks = (event.keysym or "").lower()
        ch = (event.char or "").lower()
        kc = getattr(event, "keycode", 0)

        if ks in ("n", "cyrillic_te") or ch in ("n", "т") or kc == 78:
            self.show_santa_note = not self.show_santa_note
            if self.show_santa_note:
                self.style_points += 77
                self.bank_6m += 77_000
                self.action_banner = "ЗАПИСКА ДЕДУ МОРОЗУ ОТКРЫТА // +77K!"
            return

        move_act = self._map_move_action(event)
        if move_act:
            self.held_actions.add(move_act)
            return

        if "shift" in ks or kc in (16, 65505, 65506):
            self._try_dash()
        elif ks == "space" or ch == " " or kc == 32:
            self._try_finisher_space()
        elif ks in ("x", "c", "cyrillic_chha", "cyrillic_es") or ch in ("x", "c", "ч", "с") or kc in (88, 67):
            self._try_poop_on_toilet()
        elif ks in ("g", "cyrillic_pe") or ch in ("g", "п") or kc == 71:
            self._try_eat_vareniki()
        elif ks in ("e", "cyrillic_u") or ch in ("e", "у") or kc == 69:
            self._interact_pickup_or_granny()
        elif ks in ("r", "cyrillic_ka") or ch in ("r", "к") or kc == 82:
            if self.state in ("dead", "victory"):
                self._skibidi_yt_triggered = False
                self.load_level(0 if self.state == "victory" else self.level_idx)
            else:
                self._start_reload()
        elif ks in ("f5", "backspace"):
            self._skibidi_yt_triggered = False
            self.load_level(self.level_idx)
        elif ks == "escape":
            if self.is_fullscreen:
                self._set_fullscreen(False)
            else:
                self.screen.bye()

    def _on_key_up(self, event):
        move_act = self._map_move_action(event)
        if move_act:
            self.held_actions.discard(move_act)

    def _on_mouse_move(self, event):
        w = self.canvas.winfo_width() or 1080
        h = self.canvas.winfo_height() or 740
        self.mouse_screen_x = event.x - w / 2.0
        self.mouse_screen_y = h / 2.0 - event.y

    def _on_lmb_down(self, _event):
        self.canvas.focus_set()
        self.mouse_down = True
        if self.state == "playing":
            self._try_attack()

    def _on_lmb_up(self, _event):
        self.mouse_down = False

    def _on_rmb_down(self, _event):
        self.canvas.focus_set()
        if self.state == "playing":
            self._interact_pickup_or_granny()

    def _trigger_parry_f(self):
        if self.state != "playing":
            return
        self.parry_window = 0.24
        self.melee_anim = 0.14
        self.melee_angle = self.p_angle
        self.melee_weapon = "katana"

        parried_any = False
        for proj in self.projectiles:
            if not proj.from_player and math.hypot(proj.x - self.px, proj.y - self.py) <= 86.0:
                ang_to_player = math.atan2(self.py - proj.y, self.px - proj.x)
                out_ang = ang_to_player + math.pi
                proj.from_player = True
                proj.parried = True
                proj.vx = math.cos(out_ang) * 980.0
                proj.vy = math.sin(out_ang) * 980.0
                proj.life = 1.6
                parried_any = True

        if parried_any:
            self.parry_flash_timer = 0.45
            self.combo_count += 1
            self.combo_timer = 3.5
            self.style_points += 250
            self.bank_6m += 150_000
            self.shake = max(self.shake, 8.0)
            self.action_banner = "PARRY [F] // ULTRA COUNTER!"
            self._spawn_burst(self.px, self.py, "#00f0ff", 10)
        else:
            self.action_banner = "PARRY STANCE [F]"

    def _try_finisher_space(self):
        if self.state != "playing":
            return
        target = None
        best_d = 76.0
        for e in self.enemies:
            if e.alive:
                d = math.hypot(e.x - self.px, e.y - self.py)
                if d < best_d:
                    best_d = d
                    target = e

        if target is not None:
            ang = math.atan2(target.y - self.py, target.x - self.px)
            self.p_angle = ang
            self.px, self.py = self._move_entity(target.x - math.cos(ang) * 16, target.y - math.sin(ang) * 16, 0.0, 0.0)
            self.finisher_anim = 0.22
            self.melee_anim = 0.20
            self.melee_angle = ang
            self.melee_weapon = "katana"
            self.action_banner = "FINISHER [SPACE] // BRUTAL!"
            self._kill_enemy(target, ang, "katana", bonus_style=220)

    def _try_poop_on_toilet(self):
        if self.state != "playing" or self.poop_cooldown > 0:
            return
        target = None
        best_d = 82.0
        for e in self.enemies:
            if e.alive and e.role == "skibidi67":
                d = math.hypot(e.x - self.px, e.y - self.py)
                if d < best_d:
                    best_d = d
                    target = e

        if target is not None:
            self.poop_cooldown = 0.45
            self.style_points += 180
            self.bank_6m += 100_000
            self.shake = max(self.shake, 6.5)
            self.action_banner = "TOILET POOPED // SKIBIDI DISGRACED!"
            self._spawn_burst(target.x, target.y, "#8b5a2b", 9)
            ang = math.atan2(target.y - self.py, target.x - self.px)
            self._kill_enemy(target, ang, "axe", bonus_style=120)
        else:
            self.poop_cooldown = 0.35
            self.action_banner = "POOP READY [X] — GET CLOSER TO TOILET"

    def _try_eat_vareniki(self):
        if self.state != "playing":
            return
        for g in self.grannies:
            if g.has_vareniki and math.hypot(g.x - self.px, g.y - self.py) <= 78.0:
                g.has_vareniki = False
                g.eat_cooldown = 6.0
                self.sim_life_pct = min(100, self.sim_life_pct + 15)
                self.vareniki_toast_timer = 1.1
                self.combo_timer = max(self.combo_timer, 3.8)
                self.style_points += 150
                self.bank_6m += 250_000
                self.action_banner = "ВАРЕНИКИ СЪЕДЕНЫ // +ЖИЗНЬ СИМУЛЯЦИИ!"
                self._spawn_burst(g.x, g.y, "#ffe600", 8)
                return

    def _try_dash(self):
        if self.state != "playing" or self.dash_cooldown > 0 or self.dash_timer > 0:
            return
        vx = 0.0
        vy = 0.0
        if "up" in self.held_actions:
            vy += 1.0
        if "down" in self.held_actions:
            vy -= 1.0
        if "left" in self.held_actions:
            vx -= 1.0
        if "right" in self.held_actions:
            vx += 1.0
        if vx == 0.0 and vy == 0.0:
            vx = math.cos(self.p_angle)
            vy = math.sin(self.p_angle)
        mag = math.hypot(vx, vy) or 1.0
        self.dash_vx = (vx / mag) * 650.0
        self.dash_vy = (vy / mag) * 650.0
        self.dash_timer = 0.14
        self.dash_cooldown = 0.48
        self.shake = max(self.shake, 4.0)
        self._spawn_burst(self.px, self.py, "#00f0ff", 5)

    def _start_reload(self):
        if self.state != "playing" or self._is_melee(self.weapon) or self.reload_timer > 0:
            return
        if self.ammo >= self.mag_size:
            return
        self.reload_timer = WEAPON_SPECS[self.weapon]["reload"]

    def _interact_pickup_or_granny(self):
        if self.state != "playing":
            return
        for g in self.grannies:
            if g.has_vareniki and math.hypot(g.x - self.px, g.y - self.py) <= 58.0:
                self._try_eat_vareniki()
                return

        best_idx = None
        best_dist = 54.0
        for idx, pk in enumerate(self.pickups):
            d = math.hypot(pk.x - self.px, pk.y - self.py)
            if d < best_dist:
                best_dist = d
                best_idx = idx
        if best_idx is not None:
            pk = self.pickups.pop(best_idx)
            if self.weapon != "fist":
                dropped = Pickup(self.px, self.py, self.weapon, self.mag_size, angle=self.p_angle)
                dropped.ammo = 0 if self._is_melee(self.weapon) else max(1, self.ammo)
                self.pickups.append(dropped)
            self.weapon = pk.kind
            self.mag_size = pk.mag_size
            self.ammo = pk.ammo
            self.reload_timer = 0.0
            self._spawn_burst(pk.x, pk.y, pk.color, 5)

    def load_level(self, idx):
        self.level_idx = idx
        title, floor_col, grid_col, walls, enemies, pickups, grannies, goats, spawn = build_level(idx)
        self.level_title = title
        self.floor_color = floor_col
        self.grid_color = grid_col
        self.walls = walls
        self.enemies = enemies
        self.pickups = pickups
        self.grannies = grannies
        self.goats = goats
        self.projectiles = []
        self.particles = []
        self.blood_decals = []
        self.held_actions.clear()
        self.mouse_down = False
        self.px, self.py = spawn
        self.cam_x, self.cam_y = self.px, self.py
        self.weapon = "katana"
        self.mag_size = 0
        self.ammo = 0
        self.fire_cooldown = 0.0
        self.reload_timer = 0.0
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.knock_vx = 0.0
        self.knock_vy = 0.0
        self.parry_window = 0.0
        self.parry_flash_timer = 0.0
        self.finisher_anim = 0.0
        self.poop_cooldown = 0.0
        self.vareniki_toast_timer = 0.0
        self.combo_count = 0
        self.combo_timer = 0.0
        self.melee_anim = 0.0
        self.shake = 0.0
        self.shake_x = 0.0
        self.shake_y = 0.0
        self.action_banner = "F: PARRY | SPACE: FINISH | X: POOP | G: VARENIKI | N: ДЕД МОРОЗ"
        self.state = "playing"

    def _collides_wall(self, x, y, radius=13.0):
        for w in self.walls:
            if (x + radius > w.x and x - radius < w.x + w.w and
                y + radius > w.y and y - radius < w.y + w.h):
                return True
        return False

    def _find_nearby_wall(self, x, y, max_dist=36.0):
        best_w = None
        best_d = max_dist
        for w in self.walls:
            cx = max(w.x, min(x, w.x + w.w))
            cy = max(w.y, min(y, w.y + w.h))
            d = math.hypot(x - cx, y - cy)
            if d < best_d:
                best_d = d
                best_w = w
        return best_w

    def _push_blood_decal(self, decal):
        self.blood_decals.append(decal)
        if len(self.blood_decals) > MAX_BLOOD_DECALS:
            del self.blood_decals[: len(self.blood_decals) - MAX_BLOOD_DECALS]

    def _add_blood_splatter(self, x, y, angle, heavy=False):
        count_floor = 3 if heavy else 2
        for _ in range(count_floor):
            ang = angle + random.uniform(-0.85, 0.85)
            dist = random.uniform(6, 38 if heavy else 20)
            bx = x + math.cos(ang) * dist
            by = y + math.sin(ang) * dist
            if not self._collides_wall(bx, by, radius=4.0):
                self._push_blood_decal(
                    BloodDecal(bx, by, angle=ang, kind="floor", size=random.uniform(9, 16) if heavy else 7.5, color=random.choice(BLOOD_COLORS))
                )

        wall = self._find_nearby_wall(x, y, max_dist=46.0)
        if wall is not None:
            wx = max(wall.x + 4, min(x + math.cos(angle) * 14, wall.x + wall.w - 4))
            wy = max(wall.y + 4, min(y + math.sin(angle) * 14, wall.y + wall.h - 4))
            self._push_blood_decal(BloodDecal(wx, wy, angle=angle, kind="wall", size=9.0, color=random.choice(BLOOD_COLORS), wall_ref=wall))

    def _kill_enemy(self, enemy, hit_angle, weapon_kind, bonus_style=100):
        if not enemy.alive:
            return
        enemy.alive = False
        self.combo_count += 1
        self.combo_timer = 3.2
        mult = max(1, min(6, self.combo_count))
        self.style_points += bonus_style * mult
        self.bank_6m += 120_000 * mult

        heavy = weapon_kind in ("shotgun", "axe", "katana", "awp") or enemy.role == "boss"
        self.shake = max(self.shake, 8.5 if heavy else 5.0)

        self._add_blood_splatter(enemy.x, enemy.y, hit_angle, heavy=heavy)
        self._spawn_burst(enemy.x, enemy.y, random.choice(BLOOD_COLORS), 8 if heavy else 5)

        self.pickups.append(
            Pickup(
                enemy.x + math.cos(hit_angle) * 10,
                enemy.y + math.sin(hit_angle) * 10,
                enemy.drop_kind,
                WEAPON_SPECS.get(enemy.drop_kind, {}).get("mag", 0),
                angle=hit_angle + random.uniform(-0.5, 0.5),
            )
        )

    def _move_entity(self, x, y, dx, dy, radius=13.0):
        nx = x + dx
        if not self._collides_wall(nx, y, radius):
            x = nx
        ny = y + dy
        if not self._collides_wall(x, ny, radius):
            y = ny
        return x, y

    def _has_line_of_sight(self, x1, y1, x2, y2):
        steps = int(math.hypot(x2 - x1, y2 - y1) / 24.0) + 1
        for s in range(1, steps):
            t = s / steps
            sx = x1 + (x2 - x1) * t
            sy = y1 + (y2 - y1) * t
            if self._collides_wall(sx, sy, radius=2.0):
                return False
        return True

    def _spawn_burst(self, x, y, color, count=6):
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                self.particles.pop(0)
            ang = random.uniform(0, math.tau)
            spd = random.uniform(70, 250)
            self.particles.append(Particle(x, y, math.cos(ang) * spd, math.sin(ang) * spd, color, random.uniform(0.16, 0.30)))

    def _angle_diff(self, a, b):
        return abs((a - b + math.pi) % (2 * math.pi) - math.pi)

    def _try_attack(self):
        if self.fire_cooldown > 0 or self.reload_timer > 0:
            return
        world_mx = self.cam_x + self.mouse_screen_x
        world_my = self.cam_y + self.mouse_screen_y
        self.p_angle = math.atan2(world_my - self.py, world_mx - self.px)

        spec = WEAPON_SPECS[self.weapon]
        if self._is_melee(self.weapon) or self.ammo <= 0:
            active_melee = self.weapon if self._is_melee(self.weapon) else "fist"
            m_spec = WEAPON_SPECS[active_melee]
            self.fire_cooldown = m_spec["cd"]
            self.melee_anim = 0.16
            self.melee_angle = self.p_angle
            self.melee_weapon = active_melee
            self.shake = max(self.shake, m_spec["shake"] * 0.5)

            reach = m_spec["reach"]
            half_arc = m_spec["arc"] * 0.65
            for e in self.enemies:
                if not e.alive:
                    continue
                dx = e.x - self.px
                dy = e.y - self.py
                dist = math.hypot(dx, dy)
                if dist <= reach + 14:
                    ang_to_e = math.atan2(dy, dx)
                    if dist < 20 or self._angle_diff(ang_to_e, self.p_angle) <= half_arc:
                        if self._has_line_of_sight(self.px, self.py, e.x, e.y):
                            self._kill_enemy(e, self.p_angle, active_melee)
            return

        self.ammo -= 1
        self.fire_cooldown = spec["cd"]
        self.shake = max(self.shake, spec["shake"])
        bx = self.px + math.cos(self.p_angle) * 18
        by = self.py + math.sin(self.p_angle) * 18

        if self.weapon == "awp":
            self.projectiles.append(Projectile(bx, by, self.p_angle, 1450, from_player=True, parried=True, kind="awp"))
        elif self.weapon == "shotgun":
            for sp in (-0.16, -0.08, 0.0, 0.08, 0.16):
                self.projectiles.append(Projectile(bx, by, self.p_angle + sp, 820, from_player=True, parried=True, kind="shotgun"))
        else:
            spd = 980 if self.weapon == "revolver" else 880
            self.projectiles.append(Projectile(bx, by, self.p_angle, spd, from_player=True, parried=True, kind=self.weapon))

    def _update_beat_stomp(self, dt):
        wave = math.sin(self.dance_phase)
        sign = 1 if wave >= 0 else -1
        if sign != self._prev_stomp_sign:
            self._prev_stomp_sign = sign
            self.beat_pulse = 1.0
            self.stomp_vx += (-54.0 if sign > 0 else 54.0)
            self.stomp_vy += -66.0

        self.beat_pulse = max(0.0, self.beat_pulse - dt * 4.2)
        stiffness = 185.0
        damping = 17.5
        ax = -stiffness * self.stomp_x - damping * self.stomp_vx
        ay = -stiffness * self.stomp_y - damping * self.stomp_vy
        self.stomp_vx += ax * dt
        self.stomp_vy += ay * dt
        self.stomp_x += self.stomp_vx * dt
        self.stomp_y += self.stomp_vy * dt

    def _update(self, dt):
        dt = max(0.001, min(dt, 0.05))
        self.shake = max(0.0, self.shake - dt * 28.0)
        if self.shake > 0:
            self.shake_x = random.uniform(-self.shake, self.shake)
            self.shake_y = random.uniform(-self.shake, self.shake)
        else:
            self.shake_x = 0.0
            self.shake_y = 0.0

        self.melee_anim = max(0.0, self.melee_anim - dt)
        self.finisher_anim = max(0.0, self.finisher_anim - dt)
        self.parry_window = max(0.0, self.parry_window - dt)
        self.parry_flash_timer = max(0.0, self.parry_flash_timer - dt)
        self.poop_cooldown = max(0.0, self.poop_cooldown - dt)
        self.vareniki_toast_timer = max(0.0, self.vareniki_toast_timer - dt)
        self.dash_timer = max(0.0, self.dash_timer - dt)
        self.dash_cooldown = max(0.0, self.dash_cooldown - dt)

        if self.combo_timer > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo_timer = 0.0
                self.combo_count = 0

        self.dance_phase += dt * 5.6
        self._update_beat_stomp(dt)

        for g in self.grannies:
            if not g.has_vareniki:
                g.eat_cooldown -= dt
                if g.eat_cooldown <= 0:
                    g.has_vareniki = True
            g.angle += math.sin(self.dance_phase * 0.4 + g.x) * 0.6 * dt
            g.x, g.y = self._move_entity(g.x, g.y, math.cos(g.angle) * 28.0 * dt, math.sin(g.angle) * 28.0 * dt, radius=11.0)

        for goat in self.goats:
            goat.walk_phase += dt * 8.0
            goat.bump_cd = max(0.0, goat.bump_cd - dt)
            d_to_p = math.hypot(self.px - goat.x, self.py - goat.y)
            if d_to_p < 220:
                goat.angle = math.atan2(self.py - goat.y, self.px - goat.x)
                goat.x, goat.y = self._move_entity(goat.x, goat.y, math.cos(goat.angle) * 115.0 * dt, math.sin(goat.angle) * 115.0 * dt, radius=13.0)
                if d_to_p < 26 and goat.bump_cd <= 0:
                    goat.bump_cd = 0.75
                    self.knock_vx += math.cos(goat.angle) * 340.0
                    self.knock_vy += math.sin(goat.angle) * 340.0
                    self.shake = max(self.shake, 4.5)
                    self.action_banner = "КОЗЁЛ ТОЛКНУЛ // НО НЕ УБИЛ!"
            else:
                goat.angle += 0.8 * dt
                goat.x, goat.y = self._move_entity(goat.x, goat.y, math.cos(goat.angle) * 45.0 * dt, math.sin(goat.angle) * 45.0 * dt, radius=13.0)

        for pt in self.particles:
            pt.x += pt.vx * dt
            pt.y += pt.vy * dt
            pt.life -= dt
        self.particles = [pt for pt in self.particles if pt.life > 0]

        if self.state == "transition":
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self.load_level(self.next_level_idx)
            return

        if self.state != "playing":
            return

        self.fire_cooldown = max(0.0, self.fire_cooldown - dt)
        if self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                self.reload_timer = 0.0
                self.ammo = self.mag_size

        if self.mouse_down and self.weapon == "uzi" and self.reload_timer <= 0:
            self._try_attack()

        if abs(self.knock_vx) > 2.0 or abs(self.knock_vy) > 2.0:
            self.px, self.py = self._move_entity(self.px, self.py, self.knock_vx * dt, self.knock_vy * dt)
            self.knock_vx *= max(0.0, 1.0 - dt * 9.0)
            self.knock_vy *= max(0.0, 1.0 - dt * 9.0)

        if self.dash_timer > 0:
            self.px, self.py = self._move_entity(self.px, self.py, self.dash_vx * dt, self.dash_vy * dt)
        else:
            vx = 0.0
            vy = 0.0
            if "up" in self.held_actions:
                vy += 1.0
            if "down" in self.held_actions:
                vy -= 1.0
            if "left" in self.held_actions:
                vx -= 1.0
            if "right" in self.held_actions:
                vx += 1.0
            if vx != 0.0 or vy != 0.0:
                mag = math.hypot(vx, vy)
                spd = 290.0 if self.combo_count >= 3 else 265.0
                self.px, self.py = self._move_entity(self.px, self.py, (vx / mag) * spd * dt, (vy / mag) * spd * dt)

        target_cam_x = self.px + self.mouse_screen_x * 0.28
        target_cam_y = self.py + self.mouse_screen_y * 0.28
        self.cam_x += (target_cam_x - self.cam_x) * min(1.0, dt * 8.5)
        self.cam_y += (target_cam_y - self.cam_y) * min(1.0, dt * 8.5)

        world_mx = self.cam_x + self.mouse_screen_x
        world_my = self.cam_y + self.mouse_screen_y
        self.p_angle = math.atan2(world_my - self.py, world_mx - self.px)

        for e in self.enemies:
            if not e.alive:
                continue
            e.skibidi_phase += dt * 9.5
            dist = math.hypot(self.px - e.x, self.py - e.y)
            sees = dist < 460 and self._has_line_of_sight(e.x, e.y, self.px, self.py)
            if sees:
                e.angle = math.atan2(self.py - e.y, self.px - e.x)
                e.cooldown -= dt
                if e.role == "skibidi67":
                    if dist > 150:
                        e.x, e.y = self._move_entity(e.x, e.y, math.cos(e.angle) * 165.0 * dt, math.sin(e.angle) * 165.0 * dt)
                    if e.cooldown <= 0:
                        e.cooldown = 1.05
                        kind = random.choice(["nasvay", "poop"])
                        sx = e.x + math.cos(e.angle) * 18
                        sy = e.y + math.sin(e.angle) * 18
                        self.projectiles.append(Projectile(sx, sy, e.angle, 390.0, from_player=False, parried=False, kind=kind))
                    elif dist < 25 and self.dash_timer <= 0 and self.parry_window <= 0:
                        self.state = "dead"
                        self.shake = 10.0
                        self._add_blood_splatter(self.px, self.py, e.angle, heavy=True)
                        self._trigger_skibidi_death_f11()
                elif e.role == "rusher":
                    if dist > 26:
                        e.x, e.y = self._move_entity(e.x, e.y, math.cos(e.angle) * 220.0 * dt, math.sin(e.angle) * 220.0 * dt)
                    elif e.cooldown <= 0 and self.dash_timer <= 0:
                        e.cooldown = 0.65
                        self.state = "dead"
                        self.shake = 10.0
                        self._add_blood_splatter(self.px, self.py, e.angle, heavy=True)
                else:
                    if dist > 210:
                        e.x, e.y = self._move_entity(e.x, e.y, math.cos(e.angle) * 95.0 * dt, math.sin(e.angle) * 95.0 * dt)
                    if e.cooldown <= 0:
                        e.cooldown = 0.85
                        sx = e.x + math.cos(e.angle) * 18
                        sy = e.y + math.sin(e.angle) * 18
                        self.projectiles.append(Projectile(sx, sy, e.angle, 460.0, from_player=False, parried=False, kind="poop"))
            else:
                e.angle += e.patrol_dir * 0.7 * dt

        alive_projs = []
        for p in self.projectiles:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.life -= dt
            if p.life <= 0 or self._collides_wall(p.x, p.y, radius=4.0):
                col = "#00f0ff" if p.parried else ("#00ff9c" if p.kind == "nasvay" else "#8b5a2b")
                self._spawn_burst(p.x, p.y, col, 2)
                continue

            hit = False
            if p.from_player:
                for e in self.enemies:
                    if e.alive and math.hypot(e.x - p.x, e.y - p.y) < 19:
                        ang = math.atan2(p.vy, p.vx)
                        self._kill_enemy(e, ang, "awp" if p.parried else self.weapon, bonus_style=200 if p.parried else 100)
                        hit = True
                        break
            else:
                if self.dash_timer <= 0 and math.hypot(self.px - p.x, self.py - p.y) < 15:
                    hit = True
                    self.state = "dead"
                    self.shake = 10.0
                    ang = math.atan2(p.vy, p.vx)
                    self._add_blood_splatter(self.px, self.py, ang, heavy=True)
                    self._trigger_skibidi_death_f11()

            if not hit:
                alive_projs.append(p)
        self.projectiles = alive_projs

        if self.state == "playing" and all(not e.alive for e in self.enemies):
            if self.level_idx + 1 < 3:
                self.state = "transition"
                self.next_level_idx = self.level_idx + 1
                self.transition_timer = self.transition_duration
                self.projectiles.clear()
                self.shake = 8.0
            else:
                self.state = "victory"

    def _is_visible(self, wx, wy, margin=90.0):
        return (abs(wx - self.cam_x) <= 540.0 + margin) and (abs(wy - self.cam_y) <= 370.0 + margin)

    def _to_screen(self, wx, wy):
        return wx - self.cam_x + self.shake_x + self.stomp_x, wy - self.cam_y + self.shake_y + self.stomp_y

    def _rot_pt(self, cx, cy, lx, ly, ang):
        ca = math.cos(ang)
        sa = math.sin(ang)
        return cx + lx * ca - ly * sa, cy + lx * sa + ly * ca

    def _poly(self, pts, fill, outline="", width=1):
        self.pen.penup()
        self.pen.goto(pts[0])
        self.pen.pendown()
        self.pen.pencolor(outline if outline else fill)
        self.pen.pensize(width if outline else 1)
        self.pen.fillcolor(fill)
        self.pen.begin_fill()
        for x, y in pts[1:]:
            self.pen.goto(x, y)
        self.pen.goto(pts[0])
        self.pen.end_fill()
        self.pen.penup()

    def _rot_poly(self, cx, cy, local_pts, ang, fill, outline="", width=1):
        self._poly([self._rot_pt(cx, cy, lx, ly, ang) for lx, ly in local_pts], fill, outline=outline, width=width)

    def _draw_space_backdrop(self):
        """Космос, звёзды и неоновая планета 14888 GTA 6."""
        for sx, sy, sz in STARS:
            px = sx - self.cam_x * 0.04
            py = sy - self.cam_y * 0.04
            self.pen.penup()
            self.pen.goto(px, py)
            self.pen.dot(sz, "#e2e8f0" if sz > 2 else "#7dd3fc")

        # Неоновая планета в космосе
        pl_x = -360 - self.cam_x * 0.05
        pl_y = 210 - self.cam_y * 0.05
        self.pen.penup()
        self.pen.goto(pl_x, pl_y - 26)
        self.pen.pencolor("#ff00aa")
        self.pen.pensize(2)
        self.pen.fillcolor("#2a0b47")
        self.pen.begin_fill()
        self.pen.circle(26)
        self.pen.end_fill()
        self.pen.penup()

        # Кольцо планеты
        self.pen.pencolor("#00f0ff")
        self.pen.pensize(1)
        self.pen.penup()
        self.pen.goto(pl_x - 42, pl_y - 4)
        self.pen.pendown()
        self.pen.goto(pl_x + 42, pl_y + 6)
        self.pen.penup()

    def _draw_freddy_backdrop(self):
        sway_x = math.sin(self.dance_phase * 0.5) * 18.0 - self.cam_x * 0.05
        bounce_y = abs(math.sin(self.dance_phase)) * 12.0 - self.cam_y * 0.05
        tilt = math.sin(self.dance_phase * 0.5) * 0.09

        bx = max(-110.0, min(110.0, sway_x))
        by = max(-35.0, min(10.0, -20.0 + bounce_y))

        fur = "#240d18"
        fur_hl = "#4a192e"
        edge = "#ff2a85"

        self._rot_poly(bx, by - 45, [(-120, -100), (-138, -10), (-124, 72), (124, 72), (138, -10), (120, -100)], tilt, fur, edge, 1)

        hx = bx + math.sin(self.dance_phase * 0.5) * 10
        hy = by + 102 + math.cos(self.dance_phase) * 5
        for ex_o in (-72, 72):
            ex, ey = self._rot_pt(hx, hy, ex_o, 48, tilt)
            self.pen.penup()
            self.pen.goto(ex, ey)
            self.pen.dot(54, fur)
        self._rot_poly(hx, hy, [(-82, -55), (-88, 8), (-64, 54), (64, 54), (88, 8), (82, -55)], tilt, fur, edge, 1)

        tx, ty = self._rot_pt(hx, hy, 0, 62, tilt)
        self._rot_poly(tx, ty, [(-34, 0), (34, 0), (28, 34), (-28, 34)], tilt, "#160624", "#00f0ff", 1)

        mx, my = self._rot_pt(hx, hy, 0, -12, tilt)
        self.pen.penup()
        self.pen.goto(mx, my)
        self.pen.dot(40, fur_hl)
        for eye_o in (-26, 26):
            gx, gy = self._rot_pt(hx, hy, eye_o, 18, tilt)
            self.pen.goto(gx, gy)
            self.pen.dot(12, "#00f0ff")

    def _draw_beat_pulse(self):
        if self.beat_pulse <= 0.15:
            return
        px = 524 - self.beat_pulse * 8
        py = 352 - self.beat_pulse * 6
        self.pen.pencolor("#ff00aa" if self.beat_pulse > 0.5 else "#4e1478")
        self.pen.pensize(2)
        self.pen.penup()
        self.pen.goto(-px, -py)
        self.pen.pendown()
        self.pen.goto(px, -py)
        self.pen.goto(px, py)
        self.pen.goto(-px, py)
        self.pen.goto(-px, -py)
        self.pen.penup()

    def _draw_skibidi67(self, e, sx, sy, r):
        thrust = abs(math.sin(e.skibidi_phase)) * 6.5
        bob_y = sy + 8.0 + thrust
        tilt = math.sin(e.skibidi_phase) * 0.22

        self.pen.penup()
        self.pen.goto(sx, bob_y - r)
        self.pen.pencolor("#00f0ff")
        self.pen.pensize(2)
        self.pen.fillcolor("#2b124c")
        self.pen.begin_fill()
        self.pen.circle(r)
        self.pen.end_fill()
        self.pen.penup()

        tx, ty = self._rot_pt(sx, bob_y, 0, thrust * 0.5, tilt)
        self.pen.goto(tx, ty - r * 0.72)
        self.pen.pencolor("#ffe600")
        self.pen.pensize(1)
        self.pen.fillcolor(e.color)
        self.pen.begin_fill()
        self.pen.circle(r * 0.72)
        self.pen.end_fill()
        self.pen.penup()

        self.pen.goto(tx, ty + r + 8)
        self.pen.pencolor("#ffe600")
        self.pen.write("67", align="center", font=("Consolas", 8, "bold"))

    def _draw_goat(self, goat):
        """Детализированный козёл с рогами, мордой, ногами и туловищем."""
        if not self._is_visible(goat.x, goat.y, 45.0):
            return
        sx, sy = self._to_screen(goat.x, goat.y)
        cy = sy + 8.0
        ang = goat.angle
        step_leg = math.sin(goat.walk_phase) * 4.0

        # Ножки козла
        for lx_o, ly_o in ((-7, -9 + step_leg), (7, -9 - step_leg), (-7, 7 - step_leg), (7, 7 + step_leg)):
            px, py = self._rot_pt(sx, cy, lx_o, ly_o, ang)
            self.pen.penup()
            self.pen.goto(px, py)
            self.pen.dot(5, "#a38462")

        # Туловище
        self._rot_poly(sx, cy, [(-13, -7), (13, -7), (13, 7), (-13, 7)], ang, "#d6c7b2", "#5c4938", 1)

        # Голова и рога
        hx, hy = self._rot_pt(sx, cy, 13, 0, ang)
        self.pen.penup()
        self.pen.goto(hx, hy)
        self.pen.dot(11, "#e8dccb")

        for horn_side in (-1.0, 1.0):
            h1x, h1y = self._rot_pt(hx, hy, 2, horn_side * 4, ang)
            h2x, h2y = self._rot_pt(hx, hy, -4, horn_side * 10, ang)
            self.pen.pencolor("#ffe600")
            self.pen.pensize(2)
            self.pen.penup()
            self.pen.goto(h1x, h1y)
            self.pen.pendown()
            self.pen.goto(h2x, h2y)
            self.pen.penup()

        self.pen.goto(sx, cy + 16)
        self.pen.pencolor("#ffe600")
        self.pen.write("КОЗЁЛ", align="center", font=("Consolas", 7, "bold"))

    def _draw_granny(self, g):
        if not self._is_visible(g.x, g.y, 45.0):
            return
        sx, sy = self._to_screen(g.x, g.y)
        cy = sy + 8.0
        self.pen.penup()
        self.pen.goto(sx, cy - 11)
        self.pen.pencolor("#ff99cc")
        self.pen.pensize(2)
        self.pen.fillcolor("#f5c2e7")
        self.pen.begin_fill()
        self.pen.circle(11)
        self.pen.end_fill()
        self.pen.penup()
        if g.has_vareniki:
            self.pen.goto(sx, cy + 16)
            self.pen.pencolor("#ffe600")
            self.pen.write("ВАРЕНИКИ [G]", align="center", font=("Consolas", 7, "bold"))

    def _draw_player(self, px_s, py_s):
        cy = py_s + 8.0
        ang = self.p_angle
        if self.melee_anim > 0:
            prog = 1.0 - (self.melee_anim / 0.16)
            sweep = self.melee_angle - 0.7 + prog * 1.4
            self.pen.pencolor("#00f0ff" if self.parry_window > 0 else "#ff00aa")
            self.pen.pensize(3)
            self.pen.penup()
            self.pen.goto(px_s + math.cos(sweep) * 14, cy + math.sin(sweep) * 14)
            self.pen.pendown()
            self.pen.goto(px_s + math.cos(sweep) * 58, cy + math.sin(sweep) * 58)
            self.pen.penup()

        ring_col = "#00f0ff" if self.parry_window > 0 else ("#00ff9c" if self.finisher_anim > 0 else "#ffe600")
        self.pen.penup()
        self.pen.goto(px_s, cy - 13)
        self.pen.pencolor(ring_col)
        self.pen.pensize(2)
        self.pen.fillcolor("#ffe600")
        self.pen.begin_fill()
        self.pen.circle(13)
        self.pen.end_fill()
        self.pen.penup()

        for ey in (-4.0, 4.0):
            ex, eey = self._rot_pt(px_s, cy, 5.0, ey, ang)
            self.pen.penup()
            self.pen.goto(ex, eey)
            self.pen.dot(3.8, "#140c00")

    def _draw_wall_3d(self, w):
        x1, y1 = self._to_screen(w.x, w.y)
        x2, y2 = self._to_screen(w.x + w.w, w.y + w.h)
        h3 = w.height * 0.45
        self._poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], w.side_color, w.edge_color, 1)
        self._poly([(x1, y1 + h3), (x2, y1 + h3), (x2, y2 + h3), (x1, y2 + h3)], w.top_color, w.edge_color, 2)

    def _draw_santa_note_card(self):
        if not self.show_santa_note:
            return
        self._poly([(-250, -90), (250, -90), (250, 95), (-250, 95)], "#120624", "#ffe600", 2)
        lines = self.santa_note_text.split("\n")
        y_pos = 64
        for i, line in enumerate(lines):
            self.pen.penup()
            self.pen.goto(0, y_pos)
            self.pen.pencolor("#ffe600" if i == 0 else "#e2e8f0")
            self.pen.write(line, align="center", font=("Consolas", 10 if i == 0 else 9, "bold"))
            y_pos -= 24
        self.pen.goto(0, -76)
        self.pen.pencolor("#00ff9c")
        self.pen.write("НАЖМИ [N] ЧТОБЫ СКРЫТЬ ЗАПИСКУ", align="center", font=("Consolas", 8, "bold"))

    def _draw_hud(self):
        hud_y = -322
        self._poly([(-510, hud_y - 34), (510, hud_y - 34), (510, hud_y + 34), (-510, hud_y + 34)], "#120624", "#00f0ff", 2)

        rank = self._style_rank()
        self.pen.penup()
        self.pen.goto(-490, hud_y + 6)
        self.pen.pencolor("#ffe600")
        self.pen.write(f"6M: ${self.bank_6m:,} | ₸{self.bank_6m:,} | ₹{self.bank_6m:,} | ₽{self.bank_6m:,}", font=("Consolas", 8, "bold"))
        self.pen.goto(-490, hud_y - 14)
        self.pen.pencolor("#00ff9c")
        self.pen.write(f"SIM-SIM-SIM LIFE:{self.sim_life_pct}% | STYLE:{rank} ({self.style_points}) | x{max(1, self.combo_count)}", font=("Consolas", 10, "bold"))

        self.pen.goto(115, hud_y - 2)
        self.pen.pencolor("#ff00aa")
        self.pen.write("[F] PARRY  [SPACE] FINISH  [X] POOP  [G] VARENIKI  [N] SANTA", font=("Consolas", 8, "bold"))

    def _render(self):
        self.pen.clear()

        self._draw_space_backdrop()
        self._draw_freddy_backdrop()
        self._draw_beat_pulse()

        step = 80
        start_x = int((self.cam_x - 580) // step) * step
        end_x = int((self.cam_x + 580) // step) * step
        start_y = int((self.cam_y - 420) // step) * step
        end_y = int((self.cam_y + 420) // step) * step

        self.pen.pencolor(self.grid_color)
        self.pen.pensize(1)
        for gx in range(start_x, end_x + step, step):
            sx1, sy1 = self._to_screen(gx, start_y)
            _, sy2 = self._to_screen(gx, end_y)
            self.pen.penup()
            self.pen.goto(sx1, sy1)
            self.pen.pendown()
            self.pen.goto(sx1, sy2)
        for gy in range(start_y, end_y + step, step):
            sx1, sy1 = self._to_screen(start_x, gy)
            sx2, _ = self._to_screen(end_x, gy)
            self.pen.penup()
            self.pen.goto(sx1, sy1)
            self.pen.pendown()
            self.pen.goto(sx2, sy1)

        for dec in self.blood_decals:
            if dec.kind == "floor" and self._is_visible(dec.x, dec.y, 40.0):
                sx, sy = self._to_screen(dec.x, dec.y)
                self.pen.penup()
                self.pen.goto(sx, sy)
                self.pen.dot(dec.size, dec.color)

        for pk in self.pickups:
            if self._is_visible(pk.x, pk.y, 35.0):
                sx, sy = self._to_screen(pk.x, pk.y)
                self._rot_poly(sx, sy, [(-14, -2.5), (14, -2.5), (14, 2.5), (-14, 2.5)], pk.angle, pk.color, "#ffffff", 1)

        for g in self.grannies:
            self._draw_granny(g)

        for goat in self.goats:
            self._draw_goat(goat)

        for e in self.enemies:
            if not e.alive or not self._is_visible(e.x, e.y, 40.0):
                continue
            sx, sy = self._to_screen(e.x, e.y)
            r = 16 if e.role == "boss" else 12
            if e.role == "skibidi67":
                self._draw_skibidi67(e, sx, sy, r)
            else:
                self.pen.penup()
                self.pen.goto(sx, sy - r + 8)
                self.pen.dot(r * 2, e.color)

        px_s, py_s = self._to_screen(self.px, self.py)
        if self.state == "playing":
            self.pen.pencolor("#00f0ff" if self.parry_window > 0 else "#ff007f")
            self.pen.pensize(1)
            self.pen.penup()
            self.pen.goto(px_s, py_s + 8)
            self.pen.pendown()
            self.pen.goto(self.mouse_screen_x, self.mouse_screen_y)
            self.pen.penup()
            self._draw_player(px_s, py_s)

        for p in self.projectiles:
            if not self._is_visible(p.x, p.y, 30.0):
                continue
            bx, by = self._to_screen(p.x, p.y)
            col = "#00f0ff" if p.parried else ("#00ff9c" if p.kind == "nasvay" else "#8b5a2b")
            self.pen.penup()
            self.pen.goto(bx, by + 8)
            self.pen.dot(9 if p.parried else 7, col)

        for pt in self.particles:
            if not self._is_visible(pt.x, pt.y, 30.0):
                continue
            tx, ty = self._to_screen(pt.x, pt.y)
            self.pen.penup()
            self.pen.goto(tx, ty + 8)
            self.pen.dot(pt.size, pt.color)

        for w in self.walls:
            self._draw_wall_3d(w)

        left_alive = sum(1 for e in self.enemies if e.alive)
        w_label = WEAPON_SPECS[self.weapon]["label"]
        ammo_str = "MELEE" if self._is_melee(self.weapon) else f"{self.ammo}/{self.mag_size}"

        self.pen.penup()
        self.pen.goto(-515, 325)
        self.pen.pencolor("#00f0ff")
        self.pen.write(f"{self.level_title}  |  ENEMIES: {left_alive}  |  {w_label} [{ammo_str}]  |  {self.action_banner}", font=("Consolas", 8, "bold"))

        if self.parry_flash_timer > 0:
            self.pen.goto(0, 240)
            self.pen.pencolor("#00f0ff")
            self.pen.write("PARRIED [F] // ULTRAKILL!", align="center", font=("Consolas", 16, "bold"))
        elif self.vareniki_toast_timer > 0:
            self.pen.goto(0, 240)
            self.pen.pencolor("#ffe600")
            self.pen.write("ВАРЕНИКИ СЪЕДЕНЫ // +ВАЙБ!", align="center", font=("Consolas", 15, "bold"))

        self._draw_santa_note_card()
        self._draw_hud()

        if self.state == "transition":
            self.pen.goto(0, 15)
            self.pen.pencolor("#00ff9c")
            self.pen.write("SECTOR CLEARED // NEXT...", align="center", font=("Consolas", 22, "bold"))
        elif self.state == "dead":
            self.pen.goto(0, 28)
            self.pen.pencolor("#ff0055")
            self.pen.write("SKIBIDI WASTED // F11 + YOUTUBE OPENED", align="center", font=("Consolas", 20, "bold"))
            self.pen.goto(0, -10)
            self.pen.pencolor("#ffe600")
            self.pen.write("PRESS [R] TO RESTART", align="center", font=("Consolas", 15, "bold"))
        elif self.state == "victory":
            self.pen.goto(0, 15)
            self.pen.pencolor("#00ff9c")
            self.pen.write("ALL SECTORS CLEARED — PRESS [R]", align="center", font=("Consolas", 20, "bold"))

        self.screen.update()

    def _loop(self):
        now_ms = self.root.tk.call("clock", "milliseconds")
        dt = (now_ms - self._last_ms) / 1000.0
        self._last_ms = now_ms

        self._update(dt)
        self._render()
        self.canvas.after(16, self._loop)

    def run(self):
        self.screen.mainloop()


if __name__ == "__main__":
    UltraHotlineSpaceSimGame().run()