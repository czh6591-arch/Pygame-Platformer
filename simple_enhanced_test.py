#!/usr/bin/env python3
"""
Simple enhanced game test - minimal version to test core functionality
"""

import pygame
import sys
import os
import math
import random

# Add the scripts directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

# Import config
try:
    import Config
    print("Config imported successfully")
except ImportError as e:
    print(f"Config import failed: {e}")
    sys.exit(1)

# Initialize pygame
pygame.init()
screen_width = 1000
screen_height = 900
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Enhanced Platformer Test')
clock = pygame.time.Clock()
fps = 60

# Simple test classes
class SimpleCoin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 215, 0), (15, 15), 12)
        pygame.draw.circle(self.image, (255, 255, 0), (15, 15), 8)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.animation_offset = 0

    def update(self):
        self.animation_offset += 0.1
        self.rect.y += math.sin(self.animation_offset) * 0.5

class SimplePotion(pygame.sprite.Sprite):
    def __init__(self, x, y, potion_type):
        super().__init__()
        self.potion_type = potion_type
        self.image = pygame.Surface((25, 35), pygame.SRCALPHA)
        if potion_type == 'jump':
            pygame.draw.rect(self.image, (0, 100, 255), (5, 5, 15, 20))
            pygame.draw.circle(self.image, (100, 200, 255), (12, 15), 3)
        else:
            pygame.draw.rect(self.image, (0, 255, 100), (5, 5, 15, 20))
            pygame.draw.circle(self.image, (150, 255, 200), (12, 15), 3)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.animation_offset = 0

    def update(self):
        self.animation_offset += 0.15
        self.rect.y += math.sin(self.animation_offset) * 0.3

class SimplePlayer:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 40, 60)
        self.vel_y = 0
        self.jumped = False
        self.double_jump_available = True
        self.is_second_jump = False
        self.dash_cooldown = 0
        self.is_dashing = False
        self.active_potions = {}
        self.potion_effects = {'jump': 1.0, 'speed': 1.0}
        self.score = 10000

    def update(self):
        # Apply gravity
        self.vel_y += 1
        self.rect.y += self.vel_y

        # Ground collision
        if self.rect.bottom > screen_height - 100:
            self.rect.bottom = screen_height - 100
            self.vel_y = 0
            self.jumped = False
            self.double_jump_available = True
            self.is_second_jump = False

        # Update cooldowns
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

        # Update potion effects
        current_time = pygame.time.get_ticks()
        for potion_type, end_time in list(self.active_potions.items()):
            if current_time > end_time:
                del self.active_potions[potion_type]
                self.potion_effects[potion_type] = 1.0

    def jump(self):
        if not self.jumped:
            self.vel_y = -15 * self.potion_effects['jump']
            self.jumped = True
        elif self.double_jump_available and not self.is_second_jump:
            self.vel_y = -12 * self.potion_effects['jump']
            self.is_second_jump = True

    def dash(self):
        if self.dash_cooldown <= 0 and self.jumped:
            self.is_dashing = True
            self.dash_cooldown = 90  # 1.5 seconds at 60fps
            # Simple dash effect
            self.vel_y = -5

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 0, 0), self.rect)
        # Draw potion effects
        if 'jump' in self.active_potions:
            pygame.draw.circle(screen, (0, 100, 255), (self.rect.centerx, self.rect.top - 10), 5)
        if 'speed' in self.active_potions:
            pygame.draw.circle(screen, (0, 255, 100), (self.rect.centerx, self.rect.top - 20), 5)

def main():
    player = SimplePlayer(100, 300)
    coins = pygame.sprite.Group()
    potions = pygame.sprite.Group()
    
    # Add some test coins and potions
    for i in range(5):
        coin = SimpleCoin(random.randint(100, 900), random.randint(100, 700))
        coins.add(coin)
    
    for i in range(3):
        potion_type = random.choice(['jump', 'speed'])
        potion = SimplePotion(random.randint(100, 900), random.randint(100, 700), potion_type)
        potions.add(potion)

    font = pygame.font.Font(None, 36)
    running = True
    
    while running:
        clock.tick(fps)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    player.jump()
                elif event.key == pygame.K_LSHIFT:
                    player.dash()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            player.rect.x -= 5 * player.potion_effects['speed']
        if keys[pygame.K_d]:
            player.rect.x += 5 * player.potion_effects['speed']

        # Update
        player.update()
        coins.update()
        potions.update()

        # Check collisions
        for coin in coins:
            if player.rect.colliderect(coin.rect):
                coin.kill()
                player.score += 10

        for potion in potions:
            if player.rect.colliderect(potion.rect):
                potion.kill()
                if potion.potion_type == 'jump':
                    player.potion_effects['jump'] = 1.5
                    player.active_potions['jump'] = pygame.time.get_ticks() + 10000  # 10 seconds
                elif potion.potion_type == 'speed':
                    player.potion_effects['speed'] = 1.5
                    player.active_potions['speed'] = pygame.time.get_ticks() + 10000  # 10 seconds

        # Draw
        screen.fill((135, 206, 235))  # Sky blue
        pygame.draw.rect(screen, (34, 139, 34), (0, screen_height - 100, screen_width, 100))  # Ground

        coins.draw(screen)
        potions.draw(screen)
        player.draw(screen)

        # UI
        score_text = font.render(f"Score: {player.score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))

        if player.dash_cooldown > 0:
            cooldown_text = font.render(f"Dash Cooldown: {player.dash_cooldown // 60:.1f}s", True, (255, 255, 0))
            screen.blit(cooldown_text, (10, 50))

        if player.double_jump_available and not player.is_second_jump:
            jump_text = font.render("Double Jump Available!", True, (255, 255, 0))
            screen.blit(jump_text, (10, 90))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()