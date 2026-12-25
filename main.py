import asyncio
import math
import random
import pygame

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except Exception:
    arabic_reshaper = None
    get_display = None

WIDTH, HEIGHT = 1000, 650
FPS = 60
BG = (17, 26, 46)
PANEL = (27, 40, 66)
WHITE = (245, 247, 250)
MUTED = (177, 190, 211)
CYAN = (72, 205, 220)
GOLD = (255, 196, 77)
GREEN = (99, 210, 143)
RED = (245, 105, 105)
GROUND = (52, 75, 84)
DIGITS = str.maketrans("0123456789-", "٠١٢٣٤٥٦٧٨٩−")

def ar(text):
    text = str(text).translate(DIGITS)
    if arabic_reshaper and get_display:
        try:
            return get_display(arabic_reshaper.reshape(text))
        except Exception:
            return text
    return text

def draw_text(screen, font, text, pos, color=WHITE, center=False):
    surf = font.render(ar(text), True, color)
    rect = surf.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    screen.blit(surf, rect)
    return rect

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("إحداثيات الإنقاذ")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        font_path = "assets/Arabic.ttf"
        try:
            self.font = pygame.font.Font(font_path, 25)
            self.small = pygame.font.Font(font_path, 19)
            self.big = pygame.font.Font(font_path, 34)
        except Exception:
            self.font = pygame.font.Font(None, 25)
            self.small = pygame.font.Font(None, 19)
            self.big = pygame.font.Font(None, 34)
        self.level = 1
        self.score = 0
        self.attempts = 3
        self.state = "question"
        self.message = "أجيبي عن سؤال الإحداثيات لفتح المقلاع."
        self.make_level()

    def make_level(self):
        limit = min(4 + self.level, 8)
        self.tx = random.choice([i for i in range(-limit, limit + 1) if i != 0])
        self.ty = random.choice([i for i in range(1, limit + 1)])
        self.options = [(self.tx, self.ty)]
        while len(self.options) < 4:
            p = (random.randint(-limit, limit), random.randint(-limit, limit))
            if p not in self.options:
                self.options.append(p)
        random.shuffle(self.options)
        self.target = (770, 365 - self.ty * 17)
        self.projectile = [230.0, 455.0]
        self.velocity = [0.0, 0.0]
        self.dragging = False
        self.launched = False
        self.attempts = 3
        self.state = "question"
        self.message = "ما إحداثيات الهدف؟ اختاري (س، ص)."

    def draw_graph(self):
        # Coordinate plane
        ox, oy, scale = 500, 340, 24
        pygame.draw.rect(self.screen, (22, 34, 57), (345, 120, 310, 390), border_radius=16)
        for i in range(-6, 7):
            x = ox + i * scale
            y = oy - i * scale
            pygame.draw.line(self.screen, (47, 65, 91), (x, 145), (x, 505), 1)
            pygame.draw.line(self.screen, (47, 65, 91), (355, y), (645, y), 1)
        pygame.draw.line(self.screen, WHITE, (355, oy), (645, oy), 2)
        pygame.draw.line(self.screen, WHITE, (ox, 500), (ox, 145), 2)
        draw_text(self.screen, self.small, "س", (640, oy - 28), CYAN)
        draw_text(self.screen, self.small, "ص", (ox + 12, 133), CYAN)
        for i in range(-6, 7):
            if i:
                draw_text(self.screen, self.small, str(i), (ox + i*scale - 8, oy + 8), MUTED)
                draw_text(self.screen, self.small, str(i), (ox + 8, oy - i*scale - 10), MUTED)
        px, py = ox + self.tx*scale, oy - self.ty*scale
        pygame.draw.circle(self.screen, GOLD, (px, py), 10)
        pygame.draw.circle(self.screen, WHITE, (px, py), 15, 2)
        draw_text(self.screen, self.small, "الهدف", (px, py-35), GOLD, True)

    def draw(self):
        s = self.screen
        s.fill(BG)
        draw_text(s, self.big, "إحداثيات الإنقاذ", (WIDTH//2, 34), CYAN, True)
        draw_text(s, self.small, f"المرحلة: {self.level}     النقاط: {self.score}     المحاولات: {self.attempts}",
                  (WIDTH//2, 82), WHITE, True)
        self.draw_graph()

        # ground and slingshot
        pygame.draw.rect(s, GROUND, (0, 535, WIDTH, 115))
        pygame.draw.line(s, (150, 103, 67), (150, 535), (150, 425), 13)
        pygame.draw.line(s, (150, 103, 67), (150, 435), (205, 400), 8)
        pygame.draw.line(s, (150, 103, 67), (150, 435), (105, 400), 8)

        # simple original character
        x, y = int(self.projectile[0]), int(self.projectile[1])
        if self.dragging or not self.launched:
            pygame.draw.line(s, GOLD, (150, 430), (x, y), 4)
        pygame.draw.circle(s, CYAN, (x, y), 25)
        pygame.draw.circle(s, WHITE, (x-8, y-5), 5)
        pygame.draw.circle(s, WHITE, (x+8, y-5), 5)
        pygame.draw.circle(s, BG, (x-8, y-5), 2)
        pygame.draw.circle(s, BG, (x+8, y-5), 2)
        pygame.draw.arc(s, BG, (x-9, y-1, 18, 15), math.pi, 2*math.pi, 2)

        # target platform
        pygame.draw.rect(s, (118, 92, 63), (735, 500, 90, 35), border_radius=6)
        pygame.draw.circle(s, GOLD, (780, 465), 27)
        pygame.draw.circle(s, (255, 229, 155), (780, 465), 15)

        # instruction panel
        pygame.draw.rect(s, PANEL, (25, 120, 290, 390), border_radius=18)
        draw_text(s, self.font, "التحدّي", (170, 148), GOLD, True)
        draw_text(s, self.small, self.message, (45, 190), WHITE)
        if self.state == "question":
            draw_text(s, self.small, "اختاري الإحداثيات الصحيحة:", (45, 235), MUTED)
            for i, opt in enumerate(self.options):
                r = pygame.Rect(45, 275 + i*48, 240, 38)
                pygame.draw.rect(s, (48, 67, 98), r, border_radius=9)
                draw_text(s, self.small, f"({opt[0]} ، {opt[1]})", r.center, WHITE, True)
        elif self.state == "aim":
            draw_text(s, self.small, "اسحبي الشخصية للخلف ثم اتركيها.", (45, 260), GREEN)
            draw_text(s, self.small, "كلما زاد السحب تغيّرت قوة الإطلاق.", (45, 295), MUTED)
        elif self.state == "won":
            draw_text(s, self.font, "أحسنتِ! أصبتِ الهدف.", (170, 275), GREEN, True)
            draw_text(s, self.small, "اضغطي على زر المرحلة التالية.", (170, 315), WHITE, True)
        elif self.state == "lost":
            draw_text(s, self.font, "انتهت المحاولات.", (170, 275), RED, True)
            draw_text(s, self.small, "يمكنك إعادة المحاولة.", (170, 315), WHITE, True)

        # buttons
        self.next_rect = pygame.Rect(370, 565, 250, 55)
        self.retry_rect = pygame.Rect(650, 565, 250, 55)
        pygame.draw.rect(s, GREEN if self.state == "won" else (65, 82, 111), self.next_rect, border_radius=13)
        pygame.draw.rect(s, CYAN, self.retry_rect, border_radius=13)
        draw_text(s, self.font, "المرحلة التالية", self.next_rect.center, BG, True)
        draw_text(s, self.font, "إعادة المحاولة", self.retry_rect.center, BG, True)
        pygame.display.flip()

    def choose(self, pos):
        for i, opt in enumerate(self.options):
            r = pygame.Rect(45, 275 + i*48, 240, 38)
            if r.collidepoint(pos):
                if opt == (self.tx, self.ty):
                    self.state = "aim"
                    self.message = "إجابة صحيحة! المقلاع جاهز."
                else:
                    self.message = "ليست صحيحة. حاولي مرة أخرى."
                return

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.state == "question":
                self.choose(event.pos)
            elif self.state == "aim":
                x, y = self.projectile
                if math.dist(event.pos, (x, y)) < 45:
                    self.dragging = True
            if self.next_rect.collidepoint(event.pos) and self.state == "won":
                self.level += 1
                self.make_level()
            if self.retry_rect.collidepoint(event.pos) and self.state in ("won", "lost"):
                self.make_level()
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.projectile[0] = max(100, min(300, event.pos[0]))
            self.projectile[1] = max(350, min(510, event.pos[1]))
        elif event.type == pygame.MOUSEBUTTONUP and self.dragging:
            self.dragging = False
            dx = 150 - self.projectile[0]
            dy = 430 - self.projectile[1]
            self.velocity = [dx * 0.13, dy * 0.13]
            self.launched = True
        return True

    def update(self, dt):
        if self.launched and self.state == "aim":
            self.velocity[1] += 420 * dt
            self.projectile[0] += self.velocity[0] * dt
            self.projectile[1] += self.velocity[1] * dt
            tx, ty = 780, 465
            if math.dist(self.projectile, (tx, ty)) < 45:
                self.state = "won"
                self.score += 10
                self.message = "وصلتِ إلى الهدف!"
            elif self.projectile[0] > WIDTH or self.projectile[1] > 535 or self.projectile[0] < 0:
                self.attempts -= 1
                self.launched = False
                self.projectile = [230.0, 455.0]
                self.velocity = [0.0, 0.0]
                if self.attempts <= 0:
                    self.state = "lost"
                    self.message = "انتهت المحاولات."
                else:
                    self.message = "لم تصيبي الهدف. حاولي مجددًا."

async def main():
    game = Game()
    running = True
    while running:
        dt = min(game.clock.tick(FPS) / 1000.0, 0.04)
        for event in pygame.event.get():
            if not game.handle_event(event):
                running = False
        game.update(dt)
        game.draw()
        await asyncio.sleep(0)
    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())
