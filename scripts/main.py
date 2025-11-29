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