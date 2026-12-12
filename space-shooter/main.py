import random
from os import path
import pygame

WIDTH, HEIGHT, FPS = 480, 600, 60
BLACK = (0, 0, 0)

img_dir = path.join(path.dirname(__file__), 'img')


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        img = pygame.image.load(path.join(img_dir, 'playerShip1_orange.png')).convert_alpha()
        self.image = pygame.transform.scale(img, (50, 38))
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0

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

all_sprites = pygame.sprite.Group()
mobs = pygame.sprite.Group()
bullets = pygame.sprite.Group()
player = Player()
all_sprites.add(player)
for _ in range(8):
    m = Mob()
    all_sprites.add(m)
    mobs.add(m)

running = True
while running:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            player.shoot()

    all_sprites.update()

    # peluru kena mob -> keduanya hilang, mob baru muncul
    hits = pygame.sprite.groupcollide(mobs, bullets, True, True)
    for _ in hits:
        m = Mob()
        all_sprites.add(m)
        mobs.add(m)

    # mob kena pemain -> selesai
    if pygame.sprite.spritecollide(player, mobs, False, pygame.sprite.collide_circle):
        running = False

    screen.fill(BLACK)
    screen.blit(background, background_rect)
    all_sprites.draw(screen)
    pygame.display.flip()

pygame.quit()
