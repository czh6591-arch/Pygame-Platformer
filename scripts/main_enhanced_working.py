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
pygame.display.set_caption('Enhanced Mazer')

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
lava_tiles = []	# group of lava tiles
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

class Character(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		# load images
		self.images_idle = []
		self.images_run = []
		self.images_jump = []
		self.images_death = []

		# load idle images
		for i in range(1, 5):
			img = pygame.image.load(Config.Player[f"idle_{i}"])
			img = pygame.transform.scale(img, (40, 60))
			img = pygame.transform.flip(img, True, False)
			self.images_idle.append(img)

		# load run images
		for i in range(1, 7):
			img = pygame.image.load(Config.Player[f"run_{i}"])
			img = pygame.transform.scale(img, (40, 60))
			img = pygame.transform.flip(img, True, False)
			self.images_run.append(img)

		# load jump images
		for i in range(1, 3):
			img = pygame.image.load(Config.Player[f"jump_{i}"])
			img = pygame.transform.scale(img, (40, 60))
			img = pygame.transform.flip(img, True, False)
			self.images_jump.append(img)

		# load death images
		for i in range(1, 9):
			img = pygame.image.load(Config.Player[f"death_{i}"])
			img = pygame.transform.scale(img, (40, 60))
			img = pygame.transform.flip(img, True, False)
			self.images_death.append(img)

		# initialize variables
		self.index = 0
		self.counter = 0
		self.image = self.images_idle[self.index]
		self.rect = self.image.get_rect()
		self.rect.x = x
		self.rect.y = y
		self.vel_y = 0
		self.jumped = False
		self.direction = 0

		# Animation variables
		self.animation_type = "idle"
		self.animation_speed = 5
		self.in_air = True

		# Enhanced game features
		self.double_jump_available = True
		self.is_second_jump = False

	# Handle player animations
	def idle_animation(self):
		self.animation_type = "idle"
		self.counter += 1

		if self.counter > self.animation_speed:
			self.counter = 0
			self.index += 1
			if self.index >= len(self.images_idle):
				self.index = 0
			self.image = self.images_idle[self.index]

	# Handle jump animation
	def jump_animation(self):
		self.animation_type = "jump"
		self.counter += 1

		if self.counter > self.animation_speed:
			self.counter = 0
			self.index += 1
			if self.index >= len(self.images_jump):
				self.index = 0
			self.image = self.images_jump[self.index]

	# Handle run animation
	def run_animation(self):
		self.animation_type = "run"
		self.counter += 1

		if self.counter > self.animation_speed:
			self.counter = 0
			self.index += 1
			if self.index >= len(self.images_run):
				self.index = 0
			self.image = self.images_run[self.index]

	# Handle death animation
	def death_animation(self):
		self.animation_type = "death"
		self.counter += 1

		if self.counter > self.animation_speed:
			self.counter = 0
			self.index += 1
			if self.index >= len(self.images_death):
				self.index = len(self.images_death) - 1
			self.image = self.images_death[self.index]

	# Handle player movement
	def controller(self):
		global dash_cooldown
		global is_dashing
		global dash_direction
		global potion_effects

		# reset variables
		dx = 0
		dy = 0
		walking_speed = 5

		# get keypresses
		key = pygame.key.get_pressed()

		# Handle horizontal movement
		if key[pygame.K_a]:
			dx -= walking_speed * potion_effects['speed']
			self.direction = -1
			self.run_animation()

		if key[pygame.K_d]:
			dx += walking_speed * potion_effects['speed']
			self.direction = 1
			self.run_animation()

		# Handle jumping
		if key[pygame.K_w] and not self.jumped and not self.in_air:
			self.vel_y = -15 * potion_effects['jump']
			self.jumped = True
			self.jump_animation()
		# Double jump
		elif key[pygame.K_w] and self.double_jump_available and not self.is_second_jump and self.in_air:
			self.vel_y = -12 * potion_effects['jump']
			self.is_second_jump = True
			self.jump_animation()
			# Visual effect for double jump
			self.add_double_jump_effect()

		# Handle dashing
		if key[pygame.K_LSHIFT] and dash_cooldown <= 0 and self.in_air:
			is_dashing = True
			dash_cooldown = dash_cooldown_max
			dash_direction = self.direction if self.direction != 0 else 1
			# Apply dash effect
			self.vel_y = -5  # Small upward boost

		# Handle idle animation
		if not key[pygame.K_a] and not key[pygame.K_d]:
			if not self.in_air:
				self.idle_animation()

		# Handle gravity
		self.vel_y += 1
		if self.vel_y > 10:
			self.vel_y = 10
		dy += self.vel_y

		# Check for collision with ground
		if self.rect.bottom + dy > screen_height - 100:
			dy = screen_height - 100 - self.rect.bottom
			self.in_air = False
			self.jumped = False
			self.double_jump_available = True
			self.is_second_jump = False
		else:
			self.in_air = True

		# Update rectangle position
		self.rect.x += dx
		self.rect.y += dy

	# Add visual effect for double jump
	def add_double_jump_effect(self):
		# Create a small yellow circle effect
		effect = pygame.Surface((20, 20), pygame.SRCALPHA)
		pygame.draw.circle(effect, (255, 255, 0, 128), (10, 10), 10)
		# You could add this to a particle system here

	# Reset double jump when landing
	def reset_double_jump(self):
		self.double_jump_available = True
		self.is_second_jump = False

	# Handle collision detection
	def collision(self):
		global game_over
		global score_count

		# collision with lava
		for tile in lava_tiles[0]:
			if tile.rect.colliderect(self.rect):
				game_over = -1

		# collision with checkpoints
		for tile in check_points[0]:
			if tile.rect.colliderect(self.rect):
				game_over = 1

		# collision with coins
		for coin in coins[0]:
			if coin.rect.colliderect(self.rect):
				coin.kill()
				score_count += 10

		# collision with potions
		for potion in potions[0]:
			if potion.rect.colliderect(self.rect):
				potion.kill()
				if potion.potion_type == 'jump':
					active_potions['jump'] = pygame.time.get_ticks() + 10000  # 10 seconds
					potion_effects['jump'] = 1.5
				elif potion.potion_type == 'speed':
					active_potions['speed'] = pygame.time.get_ticks() + 10000  # 10 seconds
					potion_effects['speed'] = 1.5

	# Draw the player
	def draw_player(self):
		global game_over
		global potion_effects

		# Update potion effects
		current_time = pygame.time.get_ticks()
		for potion_type in list(active_potions.keys()):
			if current_time > active_potions[potion_type]:
				del active_potions[potion_type]
				potion_effects[potion_type] = 1.0

		# Handle player movement
		self.controller()

		# Handle collision
		self.collision()

		# Draw the player
		if game_over == -1:
			self.death_animation()

		screen.blit(self.image, self.rect)

		# Draw potion effect indicators
		if 'jump' in active_potions:
			pygame.draw.circle(screen, (0, 100, 255), (self.rect.centerx, self.rect.top - 10), 5)
		if 'speed' in active_potions:
			pygame.draw.circle(screen, (0, 255, 100), (self.rect.centerx, self.rect.top - 20), 5)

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

	# Draw the background
	def draw_world(self):
		screen.blit(self.background, (0, 0))

	# Draw the world data from the tiles we created
	def draw_tiles(self):
		if world_tiles:
			for tile in world_tiles:
				screen.blit(tile[0], tile[1])

# -----------------------------------------------------------------------------------------------------------

class UI:
	def __init__(self):
		self.font = pygame.font.SysFont('comicsansms', 24)
		self.font_small = pygame.font.SysFont('comicsansms', 16)

	def draw_text(self, text, color, x, y, font=None):
		if font is None:
			font = self.font
		text_surface = font.render(text, True, color)
		screen.blit(text_surface, (x, y))

	def draw_all(self):
		global score_count
		global dash_cooldown
		global dash_cooldown_max
		global active_potions

		# Draw score
		self.draw_text(f'Coins: {score_count}', Config.Colors["yellow"], 10, 10)

		# Draw dash cooldown
		if dash_cooldown > 0:
			cooldown_percent = (dash_cooldown / dash_cooldown_max) * 100
			self.draw_text(f'Dash CD: {cooldown_percent:.0f}%', Config.Colors["red"], 10, 40)
		else:
			self.draw_text('Dash Ready!', Config.Colors["green"], 10, 40)

		# Draw potion effects
		y_offset = 70
		for potion_type in active_potions:
			if potion_type == 'jump':
				self.draw_text('Jump Boost!', Config.Colors["blue"], 10, y_offset)
				y_offset += 25
			elif potion_type == 'speed':
				self.draw_text('Speed Boost!', Config.Colors["green"], 10, y_offset)
				y_offset += 25

# -----------------------------------------------------------------------------------------------------------

class Shop:
	def __init__(self):
		self.font = pygame.font.SysFont('comicsansms', 24)
		self.font_small = pygame.font.SysFont('comicsansms', 18)
		self.button_width = 200
		self.button_height = 50
		self.shop_x = screen_width // 2 - 150
		self.shop_y = screen_height // 2 - 100

	def draw_shop_item(self, text, price, x, y, color):
		# Draw button background
		pygame.draw.rect(screen, color, (x, y, self.button_width, self.button_height))
		pygame.draw.rect(screen, Config.Colors["black"], (x, y, self.button_width, self.button_height), 2)
		
		# Draw text
		item_text = self.font_small.render(text, True, Config.Colors["white"])
		price_text = self.font_small.render(f'Price: {price}', True, Config.Colors["yellow"])
		screen.blit(item_text, (x + 10, y + 5))
		screen.blit(price_text, (x + 10, y + 25))

	def handle_shop_click(self, pos):
		global score_count
		global shop_open
		global potion_effects
		global active_potions

		# Jump potion button
		jump_button_rect = pygame.Rect(self.shop_x + 50, self.shop_y + 50, self.button_width, self.button_height)
		if jump_button_rect.collidepoint(pos) and score_count >= jump_potion_price:
			score_count -= jump_potion_price
			active_potions['jump'] = pygame.time.get_ticks() + 15000  # 15 seconds
			potion_effects['jump'] = 1.5
			shop_open = False

		# Speed potion button
		speed_button_rect = pygame.Rect(self.shop_x + 50, self.shop_y + 120, self.button_width, self.button_height)
		if speed_button_rect.collidepoint(pos) and score_count >= speed_potion_price:
			score_count -= speed_potion_price
			active_potions['speed'] = pygame.time.get_ticks() + 15000  # 15 seconds
			potion_effects['speed'] = 1.5
			shop_open = False

		# Close button
		close_button_rect = pygame.Rect(self.shop_x + 50, self.shop_y + 190, self.button_width, self.button_height)
		if close_button_rect.collidepoint(pos):
			shop_open = False

	def draw(self):
		global shop_open

		if not shop_open:
			return

		# Draw shop background
		pygame.draw.rect(screen, Config.Colors["gray"], (self.shop_x, self.shop_y, 300, 250))
		pygame.draw.rect(screen, Config.Colors["black"], (self.shop_x, self.shop_y, 300, 250), 3)

		# Draw title
		title_text = self.font.render('SHOP', True, Config.Colors["black"])
		screen.blit(title_text, (self.shop_x + 100, self.shop_y + 10))

		# Draw shop items
		self.draw_shop_item("Jump Potion", jump_potion_price, self.shop_x + 50, self.shop_y + 50, Config.Colors["blue"])
		self.draw_shop_item("Speed Potion", speed_potion_price, self.shop_x + 50, self.shop_y + 120, Config.Colors["green"])
		self.draw_shop_item("Close Shop", 0, self.shop_x + 50, self.shop_y + 190, Config.Colors["red"])

		# Draw current coins
		coins_text = self.font.render(f'Coins: {score_count}', True, Config.Colors["yellow"])
		screen.blit(coins_text, (self.shop_x + 50, self.shop_y + 220))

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
		try:
			# Try to load the actual button images
			self.start_img = pygame.image.load("sprites/UI/play_button.png")
			self.exit_img = pygame.image.load("sprites/UI/quit_button.png")
			self.restart_img = pygame.image.load("sprites/UI/continue_button.png")
			
			# Scale images to appropriate size
			self.start_img = pygame.transform.scale(self.start_img, (150, 60))
			self.exit_img = pygame.transform.scale(self.exit_img, (150, 60))
			self.restart_img = pygame.transform.scale(self.restart_img, (150, 60))
			
		except Exception as e:
			print(f"Could not load button images: {e}")
			# Create simple button images if files not found
			self.start_img = pygame.Surface((150, 60))
			self.start_img.fill((0, 255, 0))
			self.exit_img = pygame.Surface((150, 60))
			self.exit_img.fill((255, 0, 0))
			self.restart_img = pygame.Surface((150, 60))
			self.restart_img.fill((0, 0, 255))

		# Position buttons with proper spacing to avoid overlap
		self.start_button = Button(425, 300, self.start_img)  # Centered
		self.exit_button = Button(425, 380, self.exit_img)  # Below start button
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
			clock.tick(fps)
			
			# draw background
			self.world.draw_world()

			# draw title
			self.draw_text('ENHANCED PLATFORMER', Config.Colors["white"], 350, 150)
			
			# draw subtitle with smaller font
			subtitle_font = pygame.font.SysFont('comicsansms', 24)
			subtitle_text = subtitle_font.render('Use W/A/D to move, SHIFT to dash, S for shop', True, Config.Colors["white"])
			screen.blit(subtitle_text, (300, 200))

			# draw buttons
			if self.start_button.draw():
				in_menu = False
				return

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
		global in_menu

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

				# Handle shop clicks
				if event.type == pygame.MOUSEBUTTONDOWN and shop_open:
					self.shop.handle_shop_click(event.pos)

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

# start the game - main game flow
game.game_menu()  # Show menu first

# If we get here, either start was clicked or game was exited
if not in_menu:  # Only start game if start was clicked
    game.start()

pygame.quit()