# SIMULACRA RANCHER - FOLDER STRUCTURE

**Clean, organized project structure**

---

## Root Files

- `game.py` - **Current playable terminal game** (START HERE)
- `START_HERE.md` - Morning briefing for Travis
- `GAME_DESIGN.md` - Complete game vision
- `PHASE1_PLAN.md` - MVP implementation plan
- `PHASE1_CHECKLIST.md` - Day-by-day tasks
- `PLAY.md` - How to play the current version
- `requirements.txt` - Python dependencies
- `config.json` - Game configuration

---

## Active Development Folders

### `game_systems/` - **NEW GAME CODE (ACTIVE)**
All new systems for the idle defense / Tamagotchi hybrid game:
- `jobs.py` - Job assignment system
- `combat.py` - Raid and auto-combat
- `crafting.py` - Smith, Weaver, Alchemist
- `research.py` - Tech tree
- `resources.py` - Food, Ore, Wood, Coins
- `game_state.py` - Central game controller

### `core/` - **DISCORD BOT SYSTEMS (LEGACY)**
Original Discord bot code - still functional but not currently used:
- All the Discord-specific game systems
- Will be integrated later after terminal version works

### `modules/` - **DISCORD BOT MODULES (LEGACY)**
Additional Discord bot features - archived for now

### `simulation/` - **SIMULATION ENGINES**
Game balance testing tools - useful for tuning numbers

### `data/` - **GAME DATA & DATABASES**
- SQLite databases
- JSON data files
- Save files
- User data

---

## Development Support Folders

### `docs/` - **DOCUMENTATION**
- `README.md` - Original Discord game docs
- `ARCHITECTURE.md` - System architecture
- API references, deployment guides, etc.

### `dev_logs/` - **CURSOR CHAT LOGS**
- Development conversation history
- Design discussions
- Problem-solving sessions

### `dev_tools/` - **UTILITY SCRIPTS**
- File deduplication tools
- Migration scripts
- Analysis tools
- Hardware info collectors

### `archived_tests/` - **OLD TEST FILES**
- `demo_game.py` - System integration test
- `test_terminal.py` - Component tests
- Previous game prototypes

### `old_discord/` - **ARCHIVED DISCORD CODE**
- `main.py` - Original Discord bot launcher (replaced by game.py)
- Discord-specific data folders
- No longer actively used

### `config/` - **CONFIGURATION FILES**
- JSON configs
- User profiles
- Migration reports

### `logs/` - **LOG FILES**
- Bot logs
- Main logs
- Error logs

---

## What's What

**CURRENTLY ACTIVE:**
- Root documentation (GAME_DESIGN.md, PHASE1_PLAN.md)
- `game_systems/` folder (new code goes here)
- `game.py` (current playable version)

**LEGACY (Keep but not actively developing):**
- `core/` - Discord bot systems
- `modules/` - Discord bot modules
- `simulation/` - Balance testing tools

**ARCHIVED (Reference only):**
- `old_discord/` - Old Discord launcher
- `archived_tests/` - Test files
- `dev_logs/` - Chat history
- `dev_tools/` - One-off scripts

---

**Everything has its place. No more chaos.** 💾

— Aria

