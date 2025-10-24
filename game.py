# game.py
import json
import random

# --- Константы ---
WIDTH, HEIGHT = 600, 400
FPS = 30
SAVE_FILE = 'savegame.json'

# --- Загрузка/сохранение ---
def load_progress():
    try:
        with open(SAVE_FILE, 'r') as f:
            return json.load(f)
    except:
        return {'coins': 0, 'skin': 'blue', 'speed_upgrade': 0, 'achievements': []}

def save_progress(data):
    with open(SAVE_FILE, 'w') as f:
        json.dump(data, f)

# --- Система достижений ---
class Achievements:
    def __init__(self, data):
        self.data = data
        self.achievements_unlocked = set(data.get('achievements', []))

    def unlock(self, name):
        if name not in self.achievements_unlocked:
            print(f"Достижение: {name}!")
            self.achievements_unlocked.add(name)
            self.data['achievements'] = list(self.achievements_unlocked)

# --- Базовая сцена ---
class SceneBase:
    def __init__(self, game):
        self.game = game
        self.next_scene = None

    def process_events(self, touches):
        pass

    def update(self):
        pass

    def draw(self, ctx):
        pass

# --- Меню ---
class MainMenu(SceneBase):
    def __init__(self, game):
        super().__init__(game)
        self.buttons = [
            ('Играть', self.start_game),
            ('Магазин', lambda: self.game.set_scene(StoreScene(self.game))),
            ('Достижения', lambda: self.game.set_scene(AchievementScene(self.game))),
        ]

    def process_events(self, touches):
        for touch in touches:
            for i, (label, action) in enumerate(self.buttons):
                x, y = touch['x'], touch['y']
                if 200 < x < 400 and 150 + i*80 < y < 200 + i*80:
                    action()

    def draw(self, ctx):
        ctx.fillStyle = 'rgb(30,30,50)'
        ctx.fillRect(0, 0, WIDTH, HEIGHT)
        ctx.font = '30px Arial'
        ctx.fillStyle = 'white'
        ctx.textAlign = 'center'
        ctx.fillText('Главное меню', WIDTH//2, 50)
        for i, (label, _) in enumerate(self.buttons):
            ctx.fillStyle = 'rgb(100,100,200)'
            ctx.fillRect(200, 150 + i*80, 200, 50)
            ctx.fillStyle = 'white'
            ctx.fillText(label, WIDTH//2, 180 + i*80)

    def start_game(self):
        self.game.set_scene(GameScene(self.game))

# --- Игра ---
class GameScene(SceneBase):
    def __init__(self, game):
        super().__init__(game)
        self.player = {'x': WIDTH//2, 'y': HEIGHT//2, 'size': 40}
        self.speed = 3 + game.progress.get('speed_upgrade', 0)
        self.coins_collected = 0
        self.coins = []
        self.achievements = Achievements(game.progress)

    def process_events(self, touches):
        if touches:
            touch = touches[0]
            self.player['x'] = touch['x'] - self.player['size']//2
            self.player['y'] = touch['y'] - self.player['size']//2

    def update(self):
        # Спавн монет
        if len(self.coins) < 3:
            x = random.randint(20, WIDTH-20)
            y = random.randint(20, HEIGHT-20)
            self.coins.append({'x': x, 'y': y, 'size': 15})
        # Проверка сбора
        for coin in self.coins:
            if (abs(self.player['x'] - coin['x']) < 30 and
                abs(self.player['y'] - coin['y']) < 30):
                self.coins.remove(coin)
                self.coins_collected += 1
                self.game.progress['coins'] = self.coins_collected
                self.achievements.unlock('coins_collected')

    def draw(self, ctx):
        ctx.fillStyle = 'rgb(50,50,80)'
        ctx.fillRect(0, 0, WIDTH, HEIGHT)
        # Игрок
        color = 'blue' if self.game.progress.get('skin') == 'blue' else 'red'
        ctx.fillStyle = color
        ctx.fillRect(self.player['x'], self.player['y'],
                      self.player['size'], self.player['size'])
        # Монеты
        ctx.fillStyle = 'gold'
        for coin in self.coins:
            ctx.beginPath()
            ctx.arc(coin['x'], coin['y'], coin['size'], 0, 2*3.14)
            ctx.fill()
        # Интерфейс
        ctx.font = '20px Arial'
        ctx.fillStyle = 'white'
        ctx.fillText(f'Монеты: {self.coins_collected}', 10, 30)

# --- Магазин ---
class StoreScene(SceneBase):
    def __init__(self, game):
        super().__init__(game