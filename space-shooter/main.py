import random
from os import path
import pygame

WIDTH, HEIGHT, FPS = 480, 600, 60
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)

img_dir = path.join(path.dirname(__file__), 'img')
snd_dir = path.join(path.dirname(__file__), 'snd')


def draw_shield_bar(surf, x, y, pct):
    pct = max(pct, 0)
    fill = (pct / 100) * 100
    pygame.draw.rect(surf, GREEN, pygame.Rect(x, y, fill, 10))
    pygame.draw.rect(surf, WHITE, pygame.Rect(x, y, 100, 10), 2)


def draw_lives(surf, x, y, lives, img):
    for i in range(lives):
        r = img.get_rect()
        r.x = x + 30 * i
        r.y = y
        surf.blit(img, r)


def show_go_screen():
    screen.blit(background, background_rect)
    draw_text(screen, 'SPACE SHOOTER', 56, WIDTH // 2, HEIGHT // 4)
    draw_text(screen, 'Panah kiri/kanan untuk bergerak, Spasi untuk menembak', 18, WIDTH // 2, HEIGHT // 2)
    draw_text(screen, 'Tekan tombol apa saja untuk mulai', 22, WIDTH // 2, HEIGHT * 3 // 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYUP:
                waiting = False


def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(pygame.font.match_font('arial'), size)
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        img = pygame.image.load(path.join(img_dir, 'playerShip1_orange.png')).convert_alpha()
        self.image = pygame.transform.scale(img, (50, 38))
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        self.shield = 100
        self.lives = 3

    def update(self):
        self.speedx = 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.speedx = -8
        if keys[pygame.K_RIGHT]:
            self.speedx = 8
        self.rect.x += self.speedx
        self.rect.right = min(self.rect.right, WIDTH)
        self.rect.left = max(self.rect.left, 0)

    def shoot(self):
        bullet = Bullet(self.rect.centerx, self.rect.top)
        all_sprites.add(bullet)
        bullets.add(bullet)
        shoot_sound.play()


class Mob(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = random.choice(meteor_images)
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * 0.4)
        self.respawn()

    def respawn(self):
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-150, -60)
        self.speedy = random.randrange(1, 8)
        self.speedx = random.randrange(-3, 3)

    def update(self):
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT + 10 or self.rect.left < -40 or self.rect.right > WIDTH + 40:
            self.respawn()


class Explosion(pygame.sprite.Sprite):
    def __init__(self, center):
        super().__init__()
        self.image = explosion_anim[0]
        self.rect = self.image.get_rect(center=center)
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 50

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame == len(explosion_anim):
                self.kill()
            else:
                center = self.rect.center
                self.image = explosion_anim[self.frame]
                self.rect = self.image.get_rect(center=center)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load(path.join(img_dir, 'laserRed16.png')).convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speedy = -10

    def update(self):
        self.rect.y += self.speedy
        if self.rect.bottom < 0:
            self.kill()


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Space Shooter')
clock = pygame.time.Clock()

background = pygame.image.load(path.join(img_dir, 'starfield.png')).convert()
background_rect = background.get_rect()
meteor_images = [pygame.image.load(path.join(img_dir, n)).convert_alpha() for n in
                 ['meteorBrown_big1.png', 'meteorBrown_med1.png', 'meteorBrown_med3.png',
                  'meteorBrown_small1.png', 'meteorBrown_small2.png', 'meteorBrown_tiny1.png']]

explosion_anim = []
for i in range(9):
    img = pygame.image.load(path.join(img_dir, f'regularExplosion0{i}.png')).convert_alpha()
    explosion_anim.append(pygame.transform.scale(img, (60, 60)))

shoot_sound = pygame.mixer.Sound(path.join(snd_dir, 'pew.wav'))
expl_sounds = [pygame.mixer.Sound(path.join(snd_dir, n)) for n in ('expl3.wav', 'expl6.wav')]
pygame.mixer.music.load(path.join(snd_dir, 'tgfcoder-FrozenJam-SeamlessLoop.ogg'))
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(loops=-1)

player_mini_img = pygame.transform.scale(
    pygame.image.load(path.join(img_dir, 'playerShip1_orange.png')).convert_alpha(), (25, 19))

game_over = True
running = True
while running:
    if game_over:
        show_go_screen()
        game_over = False
        all_sprites = pygame.sprite.Group()
        mobs = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player)
        for _ in range(8):
            m = Mob()
            all_sprites.add(m)
            mobs.add(m)
        score = 0

    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            player.shoot()

    all_sprites.update()

    hits = pygame.sprite.groupcollide(mobs, bullets, True, True)
    for hit in hits:
        score += 50 - hit.radius
        random.choice(expl_sounds).play()
        all_sprites.add(Explosion(hit.rect.center))
        m = Mob()
        all_sprites.add(m)
        mobs.add(m)

    # meteor menabrak pemain: shield berkurang, nyawa habis -> game over
    hits = pygame.sprite.spritecollide(player, mobs, True, pygame.sprite.collide_circle)
    for hit in hits:
        player.shield -= hit.radius * 2
        all_sprites.add(Explosion(hit.rect.center))
        m = Mob()
        all_sprites.add(m)
        mobs.add(m)
        if player.shield <= 0:
            all_sprites.add(Explosion(player.rect.center))
            player.lives -= 1
            player.shield = 100
            if player.lives == 0:
                game_over = True

    screen.fill(BLACK)
    screen.blit(background, background_rect)
    all_sprites.draw(screen)
    draw_text(screen, str(score), 18, WIDTH // 2, 10)
    draw_shield_bar(screen, 5, 5, player.shield)
    draw_lives(screen, WIDTH - 100, 5, player.lives, player_mini_img)
    pygame.display.flip()

pygame.quit()
