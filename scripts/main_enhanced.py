# ------------ imports ------------
import Config
import Levels

import random
import pygame
from pygame.locals import *
from pygame import mixer
import math
import time

# ------------ Globals ------------

# dimensions: 18 x 20
screen_width = 1000 			# screen width
screen_height = 900 			# screen height
tile_size = 50
world_tiles = []				# first layer

pygame.init()
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Mazer')

in_menu = True
game_finished = False
game_over = 0 					# Game-Over flag
current_level = 0				# level counter
max_levels = 3					# number of game levels (0 indexed)
score_count = 10000				# coin score count - starting with 10000 for testing

# ------------ New Game Systems ------------
# Double jump system
double_jump_available = True

# Dash system
dash_cooldown = 0
dash_duration = 0
dash_speed = 15
dash_distance = 100
dash_cooldown_max = 90  # 1.5 seconds at 60fps
dash_duration_max = 10  # dash lasts for 10 frames
is_dashing = False
dash_direction = 1

# Potion system
active_potions = {}  # {'jump': end_time, 'speed': end_time}
potion_effects = {'jump': 1.0, 'speed': 1.0}  # multipliers

# Shop system
shop_open = False
jump_potion_price = 150
speed_potion_price = 200

	# --> Sounds
pygame.mixer.pre_init(44100, -16, 2, 512)
mixer.init()

sounds = []
menu_sound = False
game_sound = False

plats = []			# group of platforms
check_points = []	# group of checkpoints
lava_tiles = []		# group of lava tiles
coins = []  # group of coins
potions = []  # group of potions

# -----------------------------------------------------------------------------------------------------------

class Coin(pygame.sprite.Sprite):
	def __init__(self, x, y, screen):
		pygame.sprite.Sprite.__init__(self)
		# Create a simple gold coin sprite
		self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
		pygame.draw.circle(self.image, (255, 215, 0), (15, 15), 12)
		pygame.draw.circle(self.image, (255, 255, 0), (15, 15), 8)
		pygame.draw.circle(self.image, (255, 215, 0), (15, 15), 4)
		self.rect = self.image.get_rect()
		self.rect.x = x + 10  # center in tile
		self.rect.y = y + 10
		self.screen = screen
		self.animation_offset = 0

	def update(self):
		# Simple floating animation
		self.animation_offset += 0.1
		self.rect.y += math.sin(self.animation_offset) * 0.5

# -----------------------------------------------------------------------------------------------------------

class Potion(pygame.sprite.Sprite):
	def __init__(self, x, y, screen, potion_type):
		pygame.sprite.Sprite.__init__(self)
		self.potion_type = potion_type  # 'jump' or 'speed'
		self.screen = screen
		
		# Create potion sprite based on type
		self.image = pygame.Surface((25, 35), pygame.SRCALPHA)
		if potion_type == 'jump':
			# Blue jump potion
			pygame.draw.rect(self.image, (0, 100, 255), (5, 5, 15, 20))
			pygame.draw.rect(self.image, (0, 150, 255), (7, 7, 11, 16))
			pygame.draw.circle(self.image, (100, 200, 255), (12, 15), 3)
		else:  # speed potion
			# Green speed potion
			pygame.draw.rect(self.image, (0, 255, 100), (5, 5, 15, 20))
			pygame.draw.rect(self.image, (100, 255, 150), (7, 7, 11, 16))
			pygame.draw.circle(self.image, (150, 255, 200), (12, 15), 3)
		
		self.rect = self.image.get_rect()
		self.rect.x = x + 12  # center in tile
		self.rect.y = y + 7
		self.animation_offset = 0

	def update(self):
		# Simple floating animation
		self.animation_offset += 0.15
		self.rect.y += math.sin(self.animation_offset) * 0.3

# -----------------------------------------------------------------------------------------------------------

class Button():
	def __init__(self, x, y, image):
		self.image = image
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.clicked = False

	def draw(self):
		action = False

		# get mouse position
		pos = pygame.mouse.get_pos()

		# check mouseover and clicked conditions
		if self.rect.collidepoint(pos):
			if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
				action = True
				self.clicked = True

		if pygame.mouse.get_pressed()[0] == 0:
			self.clicked = False


		# draw button
		screen.blit(self.image, self.rect)

		return action

# -----------------------------------------------------------------------------------------------------------

class CheckPoint(pygame.sprite.Sprite):
	def __init__(self, x, y, screen):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load(Config.Sprites["sign"])
		self.image = pygame.transform.scale(img, (int(tile_size // 1.3), int(tile_size // 1.3)) )
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y + 63 # adjust the height to go ontop of grass

# -----------------------------------------------------------------------------------------------------------

class Lava(pygame.sprite.Sprite):
	def __init__(self, x, y, screen):
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load(Config.Sprites["lava"])
		self.image = pygame.transform.scale(img, (tile_size, tile_size))
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y

# -----------------------------------------------------------------------------------------------------------

class Platform(pygame.sprite.Sprite):
	def __init__(self, x, y, move_x, move_y, screen):
		self.screen = screen
		pygame.sprite.Sprite.__init__(self)
		img = pygame.image.load(Config.Sprites["ground_2"])
		self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))

		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y

		self.move_direction = 1
		self.move_counter = random.randint(0, 40)

		self.move_x = move_x # flag to move in x direction
		self.move_y = move_y # flag to move in y direction

	# handle platform movement
	def update(self):
		self.rect.x += self.move_direction * self.move_x
		self.rect.y += self.move_direction * self.move_y
		self.move_counter += 1

		if abs(self.move_counter) > 50:
			self.move_direction *= -1
			self.move_counter *= -1

# -----------------------------------------------------------------------------------------------------------

class World():
	def __init__(self):
		self.assets = {}
		self.load_assets()
		self.initialize_tiles()

	# Load game assets
	def load_assets(self):
		# Load the background
		self.background = pygame.image.load(Config.Sprites["background"])
		self.background = pygame.transform.scale(self.background, (screen_width, screen_height))

		# Create an asset dictionary
		for name, path in Config.Sprites.items():
			if name != "background":
				self.assets[name] =  pygame.image.load(path)

	# Makes an image game object
	def create_tile(self, row, col, name, custom_size, custom_location):
		global tile_size
		global world_tiles

		# default size
		if not custom_size:

			img = pygame.transform.scale(self.assets[name], (tile_size, tile_size))
			img_rect = img.get_rect()

			if not custom_location:
				img_rect.x = col * tile_size
				img_rect.y = row * tile_size
				t = (img, img_rect)
				world_tiles.append(t)
			else:
				img_rect.x = custom_location[0]
				img_rect.y = custom_location[1]
				t = (img, img_rect)
				world_tiles.append(t)

		else:
			img = pygame.transform.scale(self.assets[name], (custom_size[0], custom_size[1]))
			img_rect = img.get_rect()

			if not custom_location:
				img_rect.x = col * tile_size
				img_rect.y = row * tile_size
				t = (img, img_rect)
				world_tiles.append(t)
			else:
				img_rect.x = custom_location[0]
				img_rect.y = custom_location[1]
				t = (img, img_rect)
				world_tiles.append(t)

	# Initialize game tiles
	def initialize_tiles(self):
		global platforms
		global check_points
		global environmentals
		global world_tiles
		global current_level

		world_tiles = []

		row = 0
		index = 0
		for r in Levels.level[current_level]:
			col = 0
			for tile in r:
				if (tile == 1):
					self.create_tile(row, col, "ground_1", False, False)

				if (tile == 2):
					self.create_tile(row, col, "ground_2", False, False)

				if (tile == 2.1):	# moving platform (Horizontal)
					platform = Platform(col * tile_size, row * tile_size , 1, 0, screen)
					plats[0].add(platform)

				if (tile == 2.2):	# moving platform (Vertical)
					platform = Platform(col * tile_size, row * tile_size , 0, 1, screen)
					plats[0].add(platform)

				if (tile == 3):
					self.create_tile(row, col, "ground_3", False, False)

				if (tile == 4):
					self.create_tile(row, col, "ground_4", False, False)

				if (tile == 5):
					self.create_tile(row, col, "ground_5", False, False)

				if (tile == 6):
					self.create_tile(row, col, "ground_6", False, False)

				if (tile == 7):
					self.create_tile(row, col, "ground_7", False, False)

				if (tile == 8):
					self.create_tile(row, col, "ground_8", False, False)

				if (tile == 9):
					self.create_tile(row, col, "ground_9", False, False)

				if (tile == 10):
					self.create_tile(row, col, "ground_10", False, False)

				if (tile == 11):
					self.create_tile(row, col, "ground_11", False, False)

				if (tile == 12):
					location = []
					location.append(col * tile_size)
					location.append(row * tile_size + 50)
					self.create_tile(row, col, "grass_1", False, location)

				if (tile == 13):
					location = []
					location.append(col * tile_size)
					location.append(row * tile_size + 50)
					self.create_tile(row, col, "grass_2", False, location)

				if (tile == 14):
					location = []
					location.append(col * tile_size)
					location.append(row * tile_size + 50)
					self.create_tile(row, col, "grass_3", False, location)

				if (tile == 15):
					location = []
					location.append(col * tile_size)
					location.append(row * tile_size + 50)
					self.create_tile(row, col, "grass_4", False, location)

				if (tile == 16):
					location = []
					location.append(col * tile_size)
					location.append(row * tile_size + 50)
					self.create_tile(row, col, "grass_5", False, location)

				if (tile == 17):
					self.create_tile(row, col, "bush_1", False, False)

				if (tile == 18):
					self.create_tile(row, col, "bush_2", False, False)

				if (tile == 19):
					self.create_tile(row, col, "tree_1", False, False)

				if (tile == 20):
					self.create_tile(row, col, "tree_2", False, False)

				if (tile == 21):
					self.create_tile(row, col, "rock_1", False, False)

				if (tile == 22):
					self.create_tile(row, col, "rock_2", False, False)

				if (tile == 23):
					check = CheckPoint(col * tile_size, row * tile_size, screen)
					check_points[0].add(check)

				if (tile == 24):
					lava = Lava(col * tile_size, row * tile_size, screen)
					lava_tiles[0].add(lava)

				# Add coins randomly
				if random.random() < 0.1 and tile == 0 and row > 5:  # 10% chance on empty tiles
					coin = Coin(col * tile_size, row * tile_size, screen)
					coins[0].add(coin)
				
				# Add potions randomly
				if random.random() < 0.05 and tile == 0 and row > 5:  # 5% chance on empty tiles
					potion_type = random.choice(['jump', 'speed'])
					potion = Potion(col * tile_size, row * tile_size, screen, potion_type)
					potions[0].add(potion)

				index += 1
				col += 1
			row += 1

		# reverse the list so assets are drawn from bottom to top
		world_tiles = [ele for ele in reversed(world_tiles)]

	# Draw the background
	def draw_world(self):
		screen.blit(self.background, (0, 0))

	# Draw the world data from the tiles we created
	def draw_tiles(self):
		if world_tiles:
			for tile in world_tiles:
				screen.blit(tile[0], tile[1])

# -----------------------------------------------------------------------------------------------------------

class Character():
	def __init__(self, x, y):
		# images
		self.idle_right = []
		self.idle_left = []

		self.run_right = []
		self.run_left = []

		self.death_right = []
		self.death_left = []

		self.jump_right = []
		self.jump_left = []

		self.img_index = 0 # current frame
		self.counter = 0 # animation speed
		self.death_counter = 0

		# load assets
		self.load_assets()
		self.image = self.idle_right[self.img_index] # first frame

		# coordinates
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.rect.w = self.image.get_width()
		self.rect.h = self.image.get_height()

		self.direction = 0
		self.vel_y = 0
		self.jumped = False
		self.in_air = False
		
		# Double jump system
		self.double_jump_available = True

		self.animation = "idle"
		self.cool_down = 10 # wait 10 frames before next img animation

	# Load all character images
	def load_assets(self):
		for name, path in Config.Player.items():
			img = pygame.image.load(path)
			img = pygame.transform.scale(img, (tile_size, tile_size))
			img_left = pygame.transform.flip(img, True, False)

			if 'idle' in name:
				self.idle_right.append(img)
				self.idle_left.append(img_left)

			if 'run' in name:
				self.run_right.append(img)
				self.run_left.append(img_left)

			if 'fall' in name:
				self.fall_right.append(img)
				self.fall_left.append(img_left)

			if 'death' in name:
				self.death_right.append(img)
				self.death_left.append(img_left)

			if 'jump' in name:
				self.jump_right.append(img)
				self.jump_left.append(img_left)

	# handle idle animation
	def idle_animation(self):
		if self.counter > self.cool_down:
			self.img_index += 1
			self.counter = 0

		if self.img_index >= len(self.idle_right):
			self.img_index = 0

		if self.direction == 1 or self.direction == 0:
			self.image = self.idle_right[self.img_index]

		if self.direction == -1:
			self.image = self.idle_left[self.img_index]

	# handle jump animation
	def jump_animation(self):
		if self.counter > self.cool_down:
			self.img_index += 1
			self.counter = 0

		if self.img_index >= len(self.jump_right):
			self.img_index = 0

		if self.direction == 1 or self.direction == 0:
			self.image = self.jump_right[self.img_index]

		if self.direction == -1:
			self.image = self.jump_left[self.img_index]

	# handle running animation
	def run_animation(self):
		if self.counter > self.cool_down:
			self.img_index += 1
			self.counter = 0

		if self.img_index >= len(self.run_right):
			self.img_index = 0

		if self.direction == 1 or self.direction == 0:
			self.image = self.run_right[self.img_index]

		if self.direction == -1:
			self.image = self.run_left[self.img_index]

	# handle death animation
	def death_animation(self):
		global game_over

		if self.death_counter > self.cool_down + 1:
			self.death_counter = 0
			game_over = -1
		else:
			self.img_index += 1

		if self.img_index >= len(self.death_right):
			self.img_index = 0

		if self.direction == 1 or self.direction == 0:
			self.image = self.death_right[self.img_index]

		if self.direction == -1:
			self.image = self.death_left[self.img_index]

		self.death_counter += 1


	# handle key presses
	def controller(self, dx, dy):
		global sounds
		global dash_cooldown
		global dash_duration
		global is_dashing
		global dash_direction
		global double_jump_available
		global potion_effects

		value = []
		key = pygame.key.get_pressed()

		# currently idle
		if not key[pygame.K_w] or not key[pygame.K_a] or not key[pygame.K_d]:
			self.counter += 1
			self.animation = "idle"

		# Enhanced jumping with double jump and potion effects
		jump_velocity = -14 * potion_effects['jump']  # Apply jump potion effect
		
		if key[pygame.K_w] and self.jumped == False and (self.in_air == False or double_jump_available):
			self.vel_y = jump_velocity
			self.jumped = True
			self.counter += 1
			self.animation = "jump"
			sounds[1].play()
			
			if self.in_air:  # This is a double jump
				double_jump_available = False
				self.is_second_jump = True
				# Add visual effect for double jump
				self.add_double_jump_effect()
			else:
				self.is_second_jump = False

		if key[pygame.K_w] == False:
			self.jumped = False

		# Dash functionality
		if key[pygame.K_LSHIFT] and dash_cooldown <= 0 and not is_dashing and self.in_air:
			is_dashing = True
			dash_duration = dash_duration_max
			dash_cooldown = dash_cooldown_max
			dash_direction = self.direction if self.direction != 0 else 1
			sounds[1].play()  # Use jump sound for dash

		# currently running right
		move_speed = 5 * potion_effects['speed']  # Apply speed potion effect
		if key[pygame.K_d]:
			dx += move_speed
			self.counter += 1
			self.direction = 1
			self.animation = "run"

		# currently running left
		if key[pygame.K_a]:
			dx -= move_speed
			self.counter += 1
			self.direction = -1
			self.animation = "run"

		value.append(dx)
		value.append(dy)
		return value

	# Add visual effect for double jump
	def add_double_jump_effect(self):
		# Create a temporary visual effect around the player
		effect_surface = pygame.Surface((60, 60), pygame.SRCALPHA)
		pygame.draw.circle(effect_surface, (255, 255, 0, 128), (30, 30), 25, 3)
		screen.blit(effect_surface, (self.rect.x - 5, self.rect.y - 5))

	# Reset double jump when landing
	def reset_double_jump(self):
		global double_jump_available
		double_jump_available = True
		self.is_second_jump = False

	# handle player collision
	def collision(self, dx, dy):
		global plats
		global check_points
		global lava_tiles
		global game_over
		global world_tiles
		global game_finished
		global current_level
		global max_levels
		global coins
		global potions
		global score_count
		global active_potions

		values = []
		collision_thresh = 20 # distance between moving platform in y dir

		self.in_air = True
		for tile in world_tiles:
			# check for collision in x direction ...
			if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.rect.w, self.rect.h):
				dx = 0 # if we collide, stop player

			# check collision in y direction of expected dy (change in y)
			if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.rect.w, self.rect.h):
				# check if jumping
				if self.vel_y < 0:
					self.vel_y = 0
					dy = tile[1].bottom - self.rect.top # dist between top of player and bottom of block

				# check if falling
				elif self.vel_y >= 0:
					self.vel_y = 0
					self.in_air = False
					dy = tile[1].top - self.rect.bottom
					self.reset_double_jump()  # Reset double jump when landing

		# check for collision with platforms
		for platform in plats[0]:
			# check for x collision using expected position (dx) value
			if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.rect.w, self.rect.h):
				dx = 0
			# check for y collision
			if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.rect.w, self.rect.h):
				# check if below platform
				if abs((self.rect.top + dy) - platform.rect.bottom) < collision_thresh:
					self.vel_y = 0
					dy = platform.rect.bottom - self.rect.top
				# check if above platform
				elif abs((self.rect.bottom + dy) - platform.rect.top) < collision_thresh:
					self.rect.bottom = platform.rect.top - 1
					self.in_air = False
					dy = 0
					self.reset_double_jump()  # Reset double jump when landing
				# move sideways with the platform
				if platform.move_x != 0:
					self.rect.x += platform.move_direction

		# check for collision with checkpoint
		if pygame.sprite.spritecollide(self, check_points[0], False):
			if current_level + 1 > max_levels:
				game_finished = True
				game_over = 0
			else:
				game_over = 1

		# check for collision with lava
		if pygame.sprite.spritecollide(self, lava_tiles[0], False):
			self.death_animation()
			self.rect.y = self.rect.y
			self.rect.x = self.rect.x

		# check for collision with coins
		coin_collisions = pygame.sprite.spritecollide(self, coins[0], True)
		for coin in coin_collisions:
			score_count += 10  # Add 10 coins per coin collected

		# check for collision with potions
		potion_collisions = pygame.sprite.spritecollide(self, potions[0], True)
		for potion in potion_collisions:
			# Apply potion effect
			current_time = pygame.time.get_ticks()
			effect_duration = 8000  # 8 seconds in milliseconds
			
			if potion.potion_type == 'jump':
				active_potions['jump'] = current_time + effect_duration
				potion_effects['jump'] = 1.5  # 50% jump boost
			elif potion.potion_type == 'speed':
				active_potions['speed'] = current_time + effect_duration
				potion_effects['speed'] = 1.5  # 50% speed boost

		values.append(dx)
		values.append(dy)
		return values

	# create a 2px rect outline around the player
	def draw_outline(self):
		pygame.draw.rect(screen, (179, 29, 18), self.rect, 2)

	# handle the player
	def draw_player(self):
		global game_over
		global is_dashing
		global dash_duration
		global dash_direction
		global dash_speed
		dx = 0
		dy = 0

		if game_over == 0:
			# Handle dash movement
			if is_dashing and dash_duration > 0:
				dx += dash_speed * dash_direction
				dash_duration -= 1
				# No gravity during dash
				self.vel_y = 0
			else:
				is_dashing = False
				dash_duration = 0

			# input handler (only if not dashing)
			if not is_dashing:
				key = self.controller(dx, dy)
				dx = key[0]
				dy = key[1]

			# animation handling
			if self.animation == "idle":
				self.idle_animation()

			if self.animation == "jump":
				self.jump_animation()

			if self.animation == "run":
				self.run_animation()

			# add gravity (only if not dashing)
			if not is_dashing:
				self.vel_y += 1
				if self.vel_y > 10:
					self.vel_y = 10
				dy += self.vel_y

			# check for collision
			col = self.collision(dx, dy)
			dx = col[0]
			dy = col[1]

			# handle out of bounds
			if self.rect.x + dx >= -25 and self.rect.x + dx <= 977:
				self.rect.x += dx

			if self.rect.y + dy >= 1000:
				game_over = -1
			else:
				self.rect.y += dy

		screen.blit(self.image, self.rect)

# -----------------------------------------------------------------------------------------------------------

class Shop():
	def __init__(self):
		self.font = pygame.font.SysFont('comicsansms', 24)
		self.title_font = pygame.font.SysFont('comicsansms', 32)
		self.button_width = 200
		self.button_height = 50
		self.shop_x = screen_width // 2 - 150
		self.shop_y = screen_height // 2 - 150
		self.error_message = ""
		self.error_timer = 0

	def draw(self):
		global shop_open
		global score_count
		global active_potions
		global potion_effects
		global jump_potion_price
		global speed_potion_price

		if not shop_open:
			return

		# Draw semi-transparent background
		shop_bg = pygame.Surface((300, 400))
		shop_bg.set_alpha(200)
		shop_bg.fill((50, 50, 50))
		screen.blit(shop_bg, (self.shop_x, self.shop_y))

		# Draw title
		title_text = self.title_font.render("SHOP", True, (255, 255, 255))
		screen.blit(title_text, (self.shop_x + 120, self.shop_y + 20))

		# Draw coins
		coins_text = self.font.render(f"Coins: {score_count}", True, (255, 215, 0))
		screen.blit(coins_text, (self.shop_x + 20, self.shop_y + 70))

		# Draw jump potion button
		jump_button_rect = pygame.Rect(self.shop_x + 50, self.shop_y + 120, self.button_width, self.button_height)
		pygame.draw.rect(screen, (0, 100, 255), jump_button_rect)
		jump_text = self.font.render(f"Jump Potion: {jump_potion_price}", True, (255, 255, 255))
		screen.blit(jump_text, (self.shop_x + 60, self.shop_y + 135))

		# Draw speed potion button
		speed_button_rect = pygame.Rect(self.shop_x + 50, self.shop_y + 190, self.button_width, self.button_height)
		pygame.draw.rect(screen, (0, 255, 100), speed_button_rect)
		speed_text = self.font.render(f"Speed Potion: {speed_potion_price}", True, (255, 255, 255))
		screen.blit(speed_text, (self.shop_x + 60, self.shop_y + 205))

		# Draw close button
		close_button_rect = pygame.Rect(self.shop_x + 50, self.shop_y + 260, self.button_width, self.button_height)
		pygame.draw.rect(screen, (255, 0, 0), close_button_rect)
		close_text = self.font.render("Close", True, (255, 255, 255))
		screen.blit(close_text, (self.shop_x + 120, self.shop_y + 275))

		# Draw error message if any
		if self.error_timer > 0:
			error_text = self.font.render(self.error_message, True, (255, 0, 0))
			screen.blit(error_text, (self.shop_x + 20, self.shop_y + 330))
			self.error_timer -= 1

		# Handle button clicks
		mouse_pos = pygame.mouse.get_pos()
		mouse_click = pygame.mouse.get_pressed()[0]

		if mouse_click:
			if jump_button_rect.collidepoint(mouse_pos):
				if score_count >= jump_potion_price:
					score_count -= jump_potion_price
					# Apply jump potion effect
					current_time = pygame.time.get_ticks()
					effect_duration = 8000  # 8 seconds in milliseconds
					active_potions['jump'] = current_time + effect_duration
					potion_effects['jump'] = 1.5  # 50% jump boost
				else:
					self.error_message = "Not enough coins!"
					self.error_timer = 120  # Show for 2 seconds

			elif speed_button_rect.collidepoint(mouse_pos):
				if score_count >= speed_potion_price:
					score_count -= speed_potion_price
					# Apply speed potion effect
					current_time = pygame.time.get_ticks()
					effect_duration = 8000  # 8 seconds in milliseconds
					active_potions['speed'] = current_time + effect_duration
					potion_effects['speed'] = 1.5  # 50% speed boost
				else:
					self.error_message = "Not enough coins!"
					self.error_timer = 120  # Show for 2 seconds

			elif close_button_rect.collidepoint(mouse_pos):
				shop_open = False

# -----------------------------------------------------------------------------------------------------------

class UI():
	def __init__(self):
		self.font = pygame.font.SysFont('comicsansms', 20)
		self.small_font = pygame.font.SysFont('comicsansms', 16)

	def draw_dash_cooldown(self):
		global dash_cooldown
		global dash_cooldown_max
		
		# Draw dash cooldown bar
		if dash_cooldown > 0:
			bar_width = 100
			bar_height = 10
			x = 50
			y = 100
			
			# Background
			pygame.draw.rect(screen, (100, 100, 100), (x, y, bar_width, bar_height))
			# Cooldown progress
			cooldown_progress = 1 - (dash_cooldown / dash_cooldown_max)
			pygame.draw.rect(screen, (255, 100, 100), (x, y, bar_width * cooldown_progress, bar_height))
			
			# Label
			label = self.small_font.render("Dash Cooldown", True, (255, 255, 255))
			screen.blit(label, (x, y - 20))

	def draw_potion_effects(self):
		global active_potions
		global potion_effects
		
		current_time = pygame.time.get_ticks()
		y_offset = 0
		
		for potion_type, end_time in list(active_potions.items()):
			if current_time > end_time:
				# Effect expired
				del active_potions[potion_type]
				potion_effects[potion_type] = 1.0
			else:
				# Draw effect bar above player
				bar_width = 40
				bar_height = 4
				x = 50
				y = 150 + y_offset
				
				# Calculate remaining time
				remaining_time = max(0, end_time - current_time)
				total_time = 8000  # 8 seconds
				progress = remaining_time / total_time
				
				# Background
				pygame.draw.rect(screen, (50, 50, 50), (x, y, bar_width, bar_height))
				# Effect progress
				if potion_type == 'jump':
					color = (0, 100, 255)  # Blue for jump
				else:
					color = (0, 255, 100)  # Green for speed
				
				pygame.draw.rect(screen, color, (x, y, bar_width * progress, bar_height))
				
				# Label
				label = self.small_font.render(f"{potion_type.title()} Boost", True, (255, 255, 255))
				screen.blit(label, (x + bar_width + 10, y - 2))
				
				y_offset += 20

	def draw_coin_count(self):
		global score_count
		coin_text = self.font.render(f"Coins: {score_count}", True, (255, 215, 0))
		screen.blit(coin_text, (screen_width - 150, 20))

	def draw_shop_hint(self):
		hint_text = self.small_font.render("Press 'S' to open shop", True, (255, 255, 255))
		screen.blit(hint_text, (screen_width - 200, screen_height - 40))

	def draw_all(self):
		self.draw_dash_cooldown()
		self.draw_potion_effects()
		self.draw_coin_count()
		if not shop_open:
			self.draw_shop_hint()

# -----------------------------------------------------------------------------------------------------------

class Game():
	def __init__(self):
		global plats
		global check_points
		global lava_tiles
		global coins
		global potions
		global sounds
		global menu_sound
		global game_sound

		# create sprite groups
		plats = [pygame.sprite.Group()]
		check_points = [pygame.sprite.Group()]
		lava_tiles = [pygame.sprite.Group()]
		coins = [pygame.sprite.Group()]
		potions = [pygame.sprite.Group()]

		# load sounds
		self.sounds()

		# load buttons
		self.buttons()

		# create world
		self.world = World()

		# create player
		self.player = Character(100, 100)

		# create UI
		self.ui = UI()

		# create shop
		self.shop = Shop()

		# load level
		self.load_level()

	# load sounds
	def sounds(self):
		for name, path in Config.Sounds.items():
			sound = pygame.mixer.Sound(path)
			sounds.append(sound)

	# load buttons
	def buttons(self):
		self.start_img = pygame.image.load(Config.UI["start"])
		self.exit_img = pygame.image.load(Config.UI["exit"])
		self.restart_img = pygame.image.load(Config.UI["restart"])

		self.start_button = Button(300, 300, self.start_img)
		self.exit_button = Button(600, 300, self.exit_img)
		self.restart_button = Button(450, 300, self.restart_img)

	# load level
	def load_level(self):
		global world_tiles
		global plats
		global check_points
		global lava_tiles
		global coins
		global potions

		# reset groups
		plats[0].empty()
		check_points[0].empty()
		lava_tiles[0].empty()
		coins[0].empty()
		potions[0].empty()

		# reset world
		self.world = World()

	# reset all groups
	def reset_groups(self):
		global plats
		global check_points
		global lava_tiles
		global coins
		global potions

		plats[0].empty()
		check_points[0].empty()
		lava_tiles[0].empty()
		coins[0].empty()
		potions[0].empty()

	# game menu
	def game_menu(self):
		global in_menu
		global menu_sound

		if not menu_sound:
			sounds[0].play()
			menu_sound = True

		while in_menu:
			# draw background
			self.world.draw_world()

			# draw buttons
			if self.start_button.draw():
				in_menu = False
				self.start()

			if self.exit_button.draw():
				in_menu = False
				self.exit_game()

			# event handler
			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					in_menu = False
					self.exit_game()

			pygame.display.update()

	# game timer
	def game_timer(self):
		global game_over
		global current_level
		global max_levels
		global game_finished
		global game_sound

		if game_over == 1:
			current_level += 1
			if current_level <= max_levels:
				self.reset_groups()
				self.load_level()
				self.player.rect.x = 100
				self.player.rect.y = 100
				game_over = 0
			else:
				game_finished = True

		if game_over == -1:
			if self.restart_button.draw():
				self.reset_groups()
				self.load_level()
				self.player.rect.x = 100
				self.player.rect.y = 100
				game_over = 0

	# start the game
	def start(self):
		global game_over
		global current_level
		global game_finished
		global dash_cooldown
		global shop_open
		global sounds
		global game_sound

		if not game_sound:
			sounds[0].stop()
			sounds[2].play()
			game_sound = True

		while not in_menu:
			clock.tick(fps)

			# draw background
			self.world.draw_world()

			# draw tiles
			self.world.draw_tiles()

			# update and draw platforms
			plats[0].update()
			plats[0].draw(screen)

			# update and draw coins
			coins[0].update()
			coins[0].draw(screen)

			# update and draw potions
			potions[0].update()
			potions[0].draw(screen)

			# draw checkpoints
			check_points[0].draw(screen)

			# draw lava
			lava_tiles[0].draw(screen)

			# draw player
			self.player.draw_player()

			# draw UI
			self.ui.draw_all()

			# draw shop
			self.shop.draw()

			# handle cooldowns
			if dash_cooldown > 0:
				dash_cooldown -= 1

			# handle game timer
			self.game_timer()

			# handle game finished
			if game_finished:
				self.draw_text('You Win!', Config.Colors["red"], 200, 200)
				self.draw_text('Press R to restart', Config.Colors["red"], 200, 300)

			# event handler
			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					in_menu = True
					self.exit_game()

				# Handle shop key
				if event.type == pygame.KEYDOWN:
					if event.key == pygame.K_s and not shop_open:
						shop_open = True

			# handle restart
			key = pygame.key.get_pressed()
			if key[pygame.K_r]:
				self.reset_groups()
				self.load_level()
				self.player.rect.x = 100
				self.player.rect.y = 100
				game_over = 0
				game_finished = False
				current_level = 0

			pygame.display.update()

	# draw text
	def draw_text(self, text, color, x, y):
		font = pygame.font.SysFont('comicsansms', 50)
		text_surface = font.render(text, True, color)
		screen.blit(text_surface, (x, y))

	# exit game
	def exit_game(self):
		pygame.quit()
		quit()

# -----------------------------------------------------------------------------------------------------------

# game properties
fps = 60
clock = pygame.time.Clock()

# create game instance
game = Game()

# start the game
game.game_menu()

pygame.quit()