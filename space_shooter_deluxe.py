import pygame
import random
import sys
import os
import json
from math import hypot


WIDTH, HEIGHT = 800, 600
FPS = 60

PLAYER_SIZE = (50, 40)     # sprite bounding box (surface size)
PLAYER_SPEED = 280         # pixels / second (frame-rate independent)
BULLET_SPEED = 600         # pixels / second
BULLET_COOLDOWN = 0.16     # seconds between shots

ASTEROID_MIN_SIZE = 20
ASTEROID_MAX_SIZE = 60
ASTEROID_BASE_SPEED = 80   # px/sec base
ASTEROID_SPAWN_BASE = 0.9  # seconds between spawns initially

PARTICLE_LIFETIME = 0.5    # seconds
PARTICLE_COUNT = 12

STARTING_LIVES = 3
LEADERBOARD_FILE = "highscores.json"
LEADERBOARD_SIZE = 5

# Colors
WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255, 60, 60)
YELLOW = (255, 230, 0)
BLUE = (100, 150, 255)
GREY = (120, 120, 120)


def load_leaderboard(path=LEADERBOARD_FILE):
    try:
        if os.path.exists(path):
            with open(path, "r") as f:
                data = json.load(f)
                return sorted([int(x) for x in data], reverse=True)[:LEADERBOARD_SIZE]
    except Exception:
        pass
    return []

def save_leaderboard(board, path=LEADERBOARD_FILE):
    try:
        board = sorted(board, reverse=True)[:LEADERBOARD_SIZE]
        with open(path, "w") as f:
            json.dump(board, f)
    except Exception:
        pass

def circle_collision(rect1, radius1, rect2, radius2):
    dx = (rect1.centerx - rect2.centerx)
    dy = (rect1.centery - rect2.centery)
    return dx*dx + dy*dy <= (radius1 + radius2)**2

# -----------------------------
# Sprite classes
# -----------------------------
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        w,h = PLAYER_SIZE
     
        self.image = pygame.Surface((w,h), pygame.SRCALPHA)
       
        pygame.draw.polygon(self.image, WHITE, [(w//2, 2), (w-2, h-6), (w//2, h-12), (2, h-6)])
       
        pygame.draw.circle(self.image, (80,120,255,80), (w//2, h-6), 10)
        self.orig_image = self.image
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH//2
        self.rect.bottom = HEIGHT - 10
        self.speed = PLAYER_SPEED
        self.radius = max(w,h)//2 * 0.5  
        self.lives = STARTING_LIVES
        self.invincible_timer = 0.0  
        self.engine_offset = 0.0

    def update(self, dt, keys):
       
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT]:
            dx = -1
        if keys[pygame.K_RIGHT]:
            dx = 1
        if keys[pygame.K_UP]:
            dy = -1
        if keys[pygame.K_DOWN]:
            dy = 1
     
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071
        self.rect.x += int(dx * self.speed * dt)
        self.rect.y += int(dy * self.speed * dt)
      
        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(WIDTH, self.rect.right)
        self.rect.top = max(0, self.rect.top)
        self.rect.bottom = min(HEIGHT, self.rect.bottom)

       
        if self.invincible_timer > 0:
            self.invincible_timer -= dt

        
        self.engine_offset += dt * 6.0

    def hit(self):
    
        if self.invincible_timer <= 0:
            self.lives -= 1
            self.invincible_timer = 1.2 
          
            self.rect.centerx = WIDTH//2
            self.rect.bottom = HEIGHT - 10

class Bullet(pygame.sprite.Sprite):
    def __init__(self, posx, posy):
        super().__init__()
        self.image = pygame.Surface((5, 14), pygame.SRCALPHA)
        pygame.draw.rect(self.image, YELLOW, (0,0,5,14))
        self.rect = self.image.get_rect(center=(posx,posy))
        self.speed = BULLET_SPEED
        self.radius = max(self.rect.width, self.rect.height) * 0.5

    def update(self, dt):
        self.rect.y -= int(self.speed * dt)
        if self.rect.bottom < 0:
            self.kill()

class Asteroid(pygame.sprite.Sprite):
    def __init__(self, difficulty_factor=1.0):
        super().__init__()
        self.size = random.randint(ASTEROID_MIN_SIZE, ASTEROID_MAX_SIZE)
        
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        
        center = (self.size//2, self.size//2)
        pygame.draw.circle(self.image, (150,50,50), center, self.size//2)
        inner = max(self.size//2 - 6, 1)
        pygame.draw.circle(self.image, (120,30,30), center, inner)
        
        self.orig_image = self.image.copy()
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.size)
        self.rect.y = random.randint(-120, -40)
       
        self.speed = ASTEROID_BASE_SPEED * (random.uniform(0.8, 1.3) + (difficulty_factor*0.5))
     
        self.angle = random.uniform(0, 360)
        self.rot_speed = random.uniform(-90, 90) * (0.6 + difficulty_factor*0.4)
        self.radius = self.size * 0.45

    def update(self, dt):
        self.rect.y += int(self.speed * dt)
     
        self.angle = (self.angle + self.rot_speed * dt) % 360
        self.image = pygame.transform.rotate(self.orig_image, self.angle)
       
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center
        if self.rect.top > HEIGHT + 50:
            self.kill()

class Particle(pygame.sprite.Sprite):
    def __init__(self, pos, vel, lifetime, color):
        super().__init__()
        self.lifetime = lifetime
        self.age = 0.0
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.color = color
        self.size = random.randint(2,4)
        self.image = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (self.size,self.size), self.size)
        self.rect = self.image.get_rect(center=pos)

    def update(self, dt):
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
        self.pos += self.vel * dt
    
        alpha = int(255 * (1 - (self.age / self.lifetime)))
        alpha = max(0, min(255, alpha))
    
        self.image = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        c = (self.color[0], self.color[1], self.color[2], alpha)
        pygame.draw.circle(self.image, c, (self.size,self.size), self.size)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH,HEIGHT))
        pygame.display.set_caption("Space Shooter Deluxe")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.bigfont = pygame.font.Font(None, 72)
        self.smallfont = pygame.font.Font(None, 24)

  
        self.all_sprites = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()

   
        self.player = Player()
        self.all_sprites.add(self.player)

    
        self.running = True
        self.state = "menu"   # "menu", "playing", "paused", "gameover"
        self.score = 0
        self.leaderboard = load_leaderboard()
        self.last_shot = 0.0
        self.asteroid_spawn_timer = 0.0
        self.asteroid_spawn_interval = ASTEROID_SPAWN_BASE
        self.time_elapsed = 0.0   # seconds while playing
        self.difficulty_factor = 0.0

    def spawn_asteroid(self):
        a = Asteroid(difficulty_factor=self.difficulty_factor)
        self.all_sprites.add(a)
        self.asteroids.add(a)

    def spawn_explosion(self, pos, size):
      
        for i in range(PARTICLE_COUNT):
            angle = random.uniform(0, 360)
            speed = random.uniform(40, 220) * (size/40)
            vx = speed * random.uniform(-1,1)
            vy = speed * random.uniform(-1,1)
            p = Particle(pos, (vx, vy), PARTICLE_LIFETIME * random.uniform(0.6,1.0), (255,180,50))
            self.all_sprites.add(p)
            self.particles.add(p)

    def reset_for_new_game(self):
       
        self.all_sprites.empty()
        self.asteroids.empty()
        self.bullets.empty()
        self.particles.empty()
        self.player = Player()
        self.all_sprites.add(self.player)
        self.score = 0
        self.time_elapsed = 0.0
        self.asteroid_spawn_interval = ASTEROID_SPAWN_BASE
        self.asteroid_spawn_timer = 0.0
        self.difficulty_factor = 0.0
        self.last_shot = 0.0

    def add_score(self, points):
        self.score += points

    def update_difficulty(self):
     
        time_factor = self.time_elapsed / 20.0
        score_factor = self.score / 200.0
        self.difficulty_factor = max(0.0, time_factor + score_factor)
        
        self.asteroid_spawn_interval = max(0.25, ASTEROID_SPAWN_BASE * (1.0 - 0.12 * self.difficulty_factor))

    def handle_events(self):
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if self.state == "menu":
                    if event.key == pygame.K_SPACE:
                        self.reset_for_new_game()
                        self.state = "playing"
                elif self.state == "playing":
                    if event.key == pygame.K_p:
                        self.state = "paused"
                elif self.state == "paused":
                    if event.key == pygame.K_p:
                        self.state = "playing"
                elif self.state == "gameover":
                    if event.key == pygame.K_r:
                        self.reset_for_new_game()
                        self.state = "playing"
                    if event.key == pygame.K_SPACE:
                        self.reset_for_new_game()
                        self.state = "playing"
        return keys

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  
            keys = self.handle_events()

            if self.state == "playing":
                self.play_update(dt, keys)

       
            self.draw()

        pygame.quit()
        sys.exit()

    def play_update(self, dt, keys):
   
        self.time_elapsed += dt
        self.update_difficulty()

      
        self.last_shot += dt
        if keys[pygame.K_SPACE] and self.last_shot >= BULLET_COOLDOWN:
         
            bx = self.player.rect.centerx
            by = self.player.rect.top + 2
            b = Bullet(bx, by)
            self.all_sprites.add(b)
            self.bullets.add(b)
            self.last_shot = 0.0

        
        self.asteroid_spawn_timer += dt
        if self.asteroid_spawn_timer >= self.asteroid_spawn_interval:
            self.spawn_asteroid()
            self.asteroid_spawn_timer = 0.0

      
        self.player.update(dt, keys)
     
        for s in list(self.bullets) + list(self.asteroids) + list(self.particles):
            s.update(dt)

       
        bullet_hits = pygame.sprite.groupcollide(self.bullets, self.asteroids, True, False)
        for bullet, ast_list in bullet_hits.items():
            for ast in ast_list:
              
                if circle_collision(bullet.rect, bullet.radius, ast.rect, ast.radius):
                
                    self.add_score(10)
                    self.spawn_explosion(ast.rect.center, ast.size)
                    ast.kill()

        for ast in list(self.asteroids):
            if circle_collision(self.player.rect, self.player.radius, ast.rect, ast.radius):
               
                if self.player.invincible_timer <= 0:
                    self.player.hit()
                    
                    self.spawn_explosion(self.player.rect.center, ast.size * 0.6)
                   
                    ast.kill()
                   
                    if self.player.lives <= 0:
                        self.state = "gameover"
                  
                        self.leaderboard.append(self.score)
                        save_leaderboard(self.leaderboard)
                        break

    

    def draw_hud(self):
     
        score_surf = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_surf, (10, 10))

  
        time_surf = self.smallfont.render(f"Time: {int(self.time_elapsed)}s", True, GREY)
        self.screen.blit(time_surf, (10, 40))

     
        for i in range(self.player.lives):
           
            x = WIDTH - 20 - i*34
            y = 12
            pts = [(x, y+6), (x+10, y+20), (x-10, y+20)]
            pygame.draw.polygon(self.screen, BLUE, pts)
    
        if self.player.invincible_timer > 0:
            inv_surf = self.smallfont.render("INVULN", True, YELLOW)
            self.screen.blit(inv_surf, (WIDTH - 110, 40))

        
        best = max(self.leaderboard) if self.leaderboard else 0
        hs_surf = self.smallfont.render(f"Best: {best}", True, WHITE)
        self.screen.blit(hs_surf, (WIDTH - 120, HEIGHT - 30))

    def draw_menu(self):
        self.screen.fill(BLACK)
        title = self.bigfont.render("SPACE SHOOTER", True, WHITE)
        instr = self.font.render("Press SPACE to Start", True, GREY)
        sub = self.smallfont.render("Arrows to move • SPACE to shoot • P to pause • R to restart on game over", True, GREY)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))
        self.screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 240))
        self.screen.blit(sub, (WIDTH//2 - sub.get_width()//2, 320))

      
        lb_title = self.font.render("Top Scores", True, WHITE)
        self.screen.blit(lb_title, (WIDTH//2 - lb_title.get_width()//2, 380))
        for i, s in enumerate(sorted(self.leaderboard, reverse=True)[:LEADERBOARD_SIZE]):
            item = self.smallfont.render(f"{i+1}. {s}", True, GREY)
            self.screen.blit(item, (WIDTH//2 - item.get_width()//2, 420 + i*26))

    def draw_pause(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,160))
        self.screen.blit(overlay, (0,0))
        ptxt = self.bigfont.render("PAUSED", True, YELLOW)
        self.screen.blit(ptxt, (WIDTH//2 - ptxt.get_width()//2, HEIGHT//2 - 40))
        hint = self.font.render("Press P to resume", True, WHITE)
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 20))

    def draw_gameover(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,180))
        self.screen.blit(overlay, (0,0))
        go = self.bigfont.render("GAME OVER", True, RED)
        self.screen.blit(go, (WIDTH//2 - go.get_width()//2, 120))
        s = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(s, (WIDTH//2 - s.get_width()//2, 220))
        best = max(self.leaderboard) if self.leaderboard else 0
        best_s = self.font.render(f"Best: {best}", True, WHITE)
        self.screen.blit(best_s, (WIDTH//2 - best_s.get_width()//2, 260))
        hint = self.font.render("Press R to Restart or SPACE to Play Again", True, GREY)
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, 340))

      
        lb_title = self.smallfont.render("Top Scores", True, WHITE)
        self.screen.blit(lb_title, (WIDTH//2 - lb_title.get_width()//2, 400))
        for i, sc in enumerate(sorted(self.leaderboard, reverse=True)[:LEADERBOARD_SIZE]):
            item = self.smallfont.render(f"{i+1}. {sc}", True, GREY)
            self.screen.blit(item, (WIDTH//2 - item.get_width()//2, 430 + i*22))

    def draw(self):
        
        self.screen.fill((8,10,20))

     
        for i in range(60):
         
            x = (i * 37) % WIDTH
            y = (i * 53) % HEIGHT
            self.screen.set_at((x,y), (20,20,30))

       
        for sprite in self.all_sprites:
            self.screen.blit(sprite.image, sprite.rect)

      
        if self.state in ("playing", "paused"):
            self.draw_hud()

        if self.state == "menu":
            self.draw_menu()
        elif self.state == "paused":
            self.draw_pause()
        elif self.state == "gameover":
            self.draw_gameover()

        pygame.display.flip()


if __name__ == "__main__":
    game = Game()
    game.run()
