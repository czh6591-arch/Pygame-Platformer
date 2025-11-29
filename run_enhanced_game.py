#!/usr/bin/env python3
"""
Enhanced Pygame Platformer Game Runner

This script runs the enhanced platformer game with all the new features:
- Double jump system
- Dash functionality with cooldown
- Potion system (Jump and Speed potions)
- Coin collection system
- Shop system
- UI improvements

Usage:
    python run_enhanced_game.py

Controls:
    W - Jump (double jump available)
    A - Move left
    D - Move right
    LSHIFT - Dash (while in air, 1.5s cooldown)
    S - Open shop (when not in shop)
    Mouse - Click buttons in shop
    R - Restart game
    ESC - Exit game
"""

import sys
import os

# Add the scripts directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

try:
    # Import and run the enhanced game
    from main_enhanced import *
    
    print("Enhanced Platformer Game loaded successfully!")
    print("\nControls:")
    print("W - Jump (double jump available)")
    print("A - Move left")
    print("D - Move right")
    print("LSHIFT - Dash (while in air, 1.5s cooldown)")
    print("S - Open shop")
    print("R - Restart game")
    print("ESC - Exit game")
    print("\nFeatures:")
    print("- Collect coins and potions")
    print("- Use shop to buy potions")
    print("- Double jump and dash mechanics")
    print("- Potion effects with visual indicators")
    
except ImportError as e:
    print(f"Error importing game modules: {e}")
    print("Make sure all required files are in the correct directories.")
    sys.exit(1)
except Exception as e:
    print(f"Error running game: {e}")
    sys.exit(1)