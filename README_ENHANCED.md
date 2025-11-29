# Enhanced Pygame Platformer

This is an enhanced version of the Pygame platformer game with multiple new gameplay features and systems.

## 🎮 New Features Implemented

### 1. Double Jump System
- **Mechanic**: Players can perform a second jump while in mid-air
- **Visual Indicator**: Yellow circle effect appears when double jumping
- **Reset**: Double jump resets when touching ground
- **Controls**: Press W (or up arrow) twice - once for normal jump, once for double jump

### 2. Dash System with Cooldown
- **Mechanic**: Players can dash forward while in mid-air
- **Cooldown**: 1.5 second cooldown between dashes
- **Visual Feedback**: Cooldown percentage displayed in UI
- **Controls**: Press Left Shift while in mid-air to dash
- **Effect**: Provides forward momentum and small upward boost

### 3. Potion System
- **Two Types of Potions**:
  - **Jump Potion** (Blue): Increases jump height by 50% for 10 seconds
  - **Speed Potion** (Green): Increases movement speed by 50% for 10 seconds
- **Visual Effects**: Colored circles appear above player when potions are active
- **Spawning**: Potions spawn randomly throughout levels (5% chance per tile)
- **Collection**: Walk over potions to collect them

### 4. Coin Collection System
- **Starting Balance**: 10,000 coins for testing purposes
- **Collection**: Walk over coins to collect them (10 coins per pickup)
- **Visual Indicator**: Coins float up and down with animation
- **Display**: Current coin count shown in top-left corner

### 5. Shop System
- **Access**: Press 'S' key to open/close shop
- **Items Available**:
  - Jump Potion: 150 coins (15-second duration)
  - Speed Potion: 200 coins (15-second duration)
- **UI**: Clean shop interface with purchase buttons
- **Functionality**: Click to purchase items with coin deduction

### 6. Enhanced UI System
- **Coin Counter**: Displays current coin balance
- **Dash Cooldown**: Shows cooldown percentage or "Dash Ready!"
- **Potion Effects**: Active potions displayed with colored indicators
- **Shop Interface**: Complete shop UI with item descriptions and prices

## 🕹️ Controls

- **Movement**: A/D keys (or Arrow keys)
- **Jump**: W key (or Up Arrow)
- **Double Jump**: W key again while in mid-air
- **Dash**: Left Shift while in mid-air
- **Shop**: S key to open/close
- **Restart**: R key to restart game
- **Mouse**: Click shop buttons to purchase items

## 🎯 Gameplay Mechanics

### Movement System
- Enhanced with potion multipliers
- Double jump adds vertical mobility
- Dash provides horizontal burst movement
- All movements affected by active potions

### Collision System
- Coins: Instant collection with coin reward
- Potions: Instant collection with effect application
- Checkpoints: Level progression trigger
- Lava: Game over trigger

### Potion Effects
- **Jump Potion**: Multiplies jump velocity by 1.5x
- **Speed Potion**: Multiplies movement speed by 1.5x
- **Duration**: 10 seconds for collected potions, 15 seconds for purchased potions
- **Visual**: Colored indicators above player character

## 🎨 Visual Features

### Animations
- Coin floating animation
- Potion bobbing animation
- Player character animations (idle, run, jump, death)
- Double jump visual effect

### UI Elements
- Clean coin counter
- Dash cooldown indicator
- Active potion status display
- Shop interface with buttons
- Game over and victory screens

## 🔧 Technical Implementation

### File Structure
```
scripts/
├── main_enhanced_working.py  # Main game file with all enhancements
├── Config.py                 # Configuration file (paths fixed)
└── Levels.py                 # Level data
```

### Key Classes
- `Character`: Player class with enhanced movement
- `Coin`: Collectible coin class
- `Potion`: Potion pickup class
- `UI`: User interface management
- `Shop`: Shop system management
- `Game`: Main game controller

### Configuration
- All sprite paths updated to work with current directory structure
- Sound system integrated
- Button system for menus and shop

## 🚀 How to Run

1. Navigate to the project directory
2. Run the enhanced version:
   ```bash
   python scripts/main_enhanced_working.py
   ```

## 🎮 Game Features Summary

✅ **Double Jump System** - Perform second jump in mid-air
✅ **Dash System** - Forward dash with cooldown
✅ **Potion System** - Jump and Speed potions with effects
✅ **Coin Collection** - Collect coins with starting balance
✅ **Shop System** - Purchase potions with collected coins
✅ **Enhanced UI** - All status indicators and shop interface
✅ **Visual Effects** - Animations and particle effects
✅ **Complete Integration** - All systems work together seamlessly

Enjoy the enhanced platformer experience with all these new gameplay features!