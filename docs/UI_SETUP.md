# Simulacra Rancher - UI Setup Guide

## Pygame UI

**Status:** ✅ Interactive UI with scaling system implemented

### Running the UI

```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# or: source venv/bin/activate  # Linux/Mac

# Run Pygame UI
python ui_game.py

# Or run terminal version (existing)
python game.py
```

### Controls

#### Keyboard Shortcuts:
- **[1]** - Overview screen (default)
- **[2]** - Drones view
- **[3]** - Buildings view
- **[4]** - Research view
- **[H]** - Hatch/open loot box
- **[B]** - Buy building (opens input prompt)
- **[/]** - Open command input
- **[ESC]** - Quit (or cancel input)
- **[Ctrl+S]** - Save game

#### Mouse:
- **Click buttons** - Execute actions (hatch, buy buildings, assign jobs)
- **Click drones** - Select drone in drones view
- **Click "Assign" buttons** - Assign job to drone (opens input)

### Resolution Scaling System

The UI uses a **base resolution** (1280x720) and scales all elements proportionally:

- **Base Resolution:** 1280x720 (all UI coordinates use this)
- **Scaling:** Uniform scaling maintains aspect ratio
- **Window Size:** Can be any size, UI automatically scales
- **Fonts:** Scale proportionally with resolution
- **Buttons:** Scale with resolution
- **Text:** All text coordinates scale automatically

**Example:**
- Base: 1280x720 → Scale: 1.0
- Window: 1920x1080 → Scale: 1.5 (all elements 50% larger)
- Window: 640x360 → Scale: 0.5 (all elements 50% smaller)

### Current Features

#### ✅ Implemented:
- **Top Bar** - Resources, time, pulse phase, drone count (scaled)
- **Overview Screen** - Main stats, resources, graveyard, buildings, research
  - **Interactive Buttons:** Hatch, Buy Farm, Buy Mine, Save
- **Drones View** - List of all alive drones with stats, jobs, HP, rarity
  - **Click to select** - Click a drone row to select it
  - **Assign buttons** - Click "Assign" to assign job (opens input)
- **Buildings View** - List of all buildings with buy buttons
  - **Buy buttons** - Click to purchase buildings directly
- **Research View** - Active research and available technologies
- **Status Bar** - Help text and controls
- **Input System** - Text input for commands, building names, job assignments
- **Auto-save** - Game saves automatically (every 60 seconds)

#### ⏳ Planned:
- **Drone Details Panel** - Click drone to see full stats
- **Unique Drone Panel** - Special view for Unique drones
- **Graveyard View** - Visual representation of dead drones
- **Combat View** - Real-time combat visualization
- **Training Panel** - Start/stop training sessions
- **Breeding Panel** - Breed drones interface
- **Loot Box Opening** - Visual loot box opening animation
- **Notifications** - Event notifications, raid warnings, etc.
- **Tooltips** - Hover tooltips for buttons and stats

### UI Architecture

```
ui/
├── __init__.py          # Package init
├── pygame_ui.py         # Main UI controller (scaling + interactive)
└── (future modules)
    ├── panels.py        # UI panel components
    ├── buttons.py       # Button widgets
    ├── dialogs.py       # Dialog boxes
    └── animations.py    # Visual effects
```

### Color Scheme

Dark theme optimized for "digital wasteland" aesthetic:
- **Background:** Dark gray/blue (20, 20, 25)
- **Panels:** Slightly lighter (30, 30, 40)
- **Text:** Light gray (220, 220, 220)
- **Accent:** Blue (100, 150, 255)
- **Resources:** Gold (cycles), Orange (bitcoins), Light Blue (silicon)
- **Status:** Green (success), Orange (warning), Red (danger)

### Interactive Elements

#### Buttons:
- **Hatch** - Opens a loot box (costs 100 cycles)
- **Farm/Mine** - Quick purchase buttons
- **Save** - Manual save
- **Assign** - Assign job to drone (in drones view)
- **Buy** - Purchase building (in buildings view)

#### Input System:
- **Building Purchase** - Press [B], type building name, press Enter
- **Command Input** - Press [/], type command, press Enter
- **Job Assignment** - Click "Assign" button, type job name, press Enter

**Supported Commands:**
- `assign <idx> <job>` - Assign job to drone
- `hatch` or `loot` - Open loot box
- `save` - Save game
- `help` - Show help

### Performance

- **60 FPS** game loop (matches backend)
- **Efficient rendering** - Only updates changed elements
- **Scalable** - Can handle 100+ drones without lag
- **Resolution independent** - Works at any window size

---

**Last Updated:** 2025-11-10  
**Version:** v2.0 (Interactive UI with Scaling)
