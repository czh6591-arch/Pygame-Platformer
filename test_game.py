#!/usr/bin/env python3
"""
Simple test to check if the enhanced game can run
"""

import pygame
import sys
import os

# Add the scripts directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

# Simple test to check if pygame and basic game elements work
try:
    pygame.init()
    print("Pygame initialized successfully")
    
    # Test basic pygame functionality
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Test Window")
    
    # Test if we can import the enhanced game modules
    try:
        from main_enhanced import Game, Character, World, Coin, Potion
        print("Enhanced game modules imported successfully")
        
        # Test basic class instantiation
        game = Game()
        print("Game class instantiated successfully")
        
        print("All tests passed! The enhanced game should work.")
        
    except ImportError as e:
        print(f"Import error: {e}")
        
        # Try importing the original main to see if that works
        try:
            from main import Game, Character, World
            print("Original game modules work, but enhanced ones don't")
        except ImportError as e2:
            print(f"Original game also failed: {e2}")
    
    pygame.quit()
    
except Exception as e:
    print(f"Test failed: {e}")
    pygame.quit()
    sys.exit(1)