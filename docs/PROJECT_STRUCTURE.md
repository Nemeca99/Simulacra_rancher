# SIMULACRA RANCHER - PROJECT STRUCTURE

**Location:** F:\Archive\  
**Status:** Phase 1 Complete - Backend Functional  
**Last Updated:** November 9, 2025

---

## 📁 ROOT STRUCTURE

```
F:\Archive\
│
├── 📂 game_systems\          # Core game code
│   ├── drone.py             # Drone class (stats, HP, equipment, inventory)
│   ├── equipment.py         # Size system, limbs, tiers
│   ├── gathering.py         # Inventory-based gathering
│   ├── resources.py         # Resource manager + merchants
│   ├── jobs.py              # Job assignment system
│   ├── buildings.py         # Building types and bonuses
│   ├── combat_v2.py         # Turn-based combat with RPS
│   ├── training.py          # Stat progression system
│   ├── research.py          # Tech tree
│   ├── crafting.py          # Crafting (stub)
│   └── game_state.py        # Main game loop controller
│
├── 📂 simulation\            # Test scripts
│   ├── test_phase1_integration.py  ✅ 10/10 passing
│   ├── test_game_balance.py
│   ├── test_buildings.py
│   └── test_backend_functions.py
│
├── 📂 tests\                 # Older test files
│   ├── test_combat.py
│   ├── test_economy.py
│   ├── test_training.py
│   └── test_save.json
│
├── 📂 docs\                  # Documentation
│   ├── GAME_DESIGN.md       # Original vision
│   ├── PHASE1_COMPLETE.md   # Phase 1 summary
│   ├── BACKEND_STATUS.md    # System status
│   ├── TECHNICAL_REFERENCE.md
│   ├── FORMULAS_REFERENCE.md
│   ├── LIMB_SYSTEM_V3_FINAL_DESIGN.md
│   └── ... (20+ docs)
│
├── 📂 archived_tests\        # Old experiments
│   ├── terminal_game.py
│   └── demo_game.py
│
├── 📂 Simulacra_Rancher_Project\  # Storage folder (empty)
│   └── (for archiving when done)
│
├── 📄 game.py               # Main entry point
├── 📄 requirements.txt      # Dependencies
├── 📄 README.md             # Main documentation
├── 📄 AGENTS.md             # AI development team
└── 📄 .gitignore            # Git config
```

---

## 🎮 GAME SYSTEMS (Core Code)

### **Production Systems**
- `drone.py` - Drone entities
- `equipment.py` - Size classes, limbs
- `gathering.py` - Resource gathering
- `resources.py` - Storage and economy
- `jobs.py` - Job assignments
- `buildings.py` - Building bonuses
- `game_state.py` - Game loop

### **Combat Systems**
- `combat_v2.py` - Turn-based combat with RPS

### **Progression Systems**
- `training.py` - Stat training
- `research.py` - Tech tree
- `crafting.py` - Item crafting (stub)

---

## 🧪 TESTING

### **simulation/** - Active Tests
All tests for Phase 1 systems:
- Integration tests ✅
- Balance simulations ✅
- Building system tests ✅
- Backend function tests ✅

### **tests/** - Archived Tests
Older test files from development:
- Combat tests
- Economy tests
- Training tests
- Save file examples

### **archived_tests/** - Historical
Early prototypes:
- Terminal game demo
- Initial gameplay tests

---

## 📚 DOCUMENTATION

### **docs/** - All Game Documentation
- Game design documents
- Phase completion summaries
- Technical references
- System status reports
- Design analysis documents

### **Root Files**
- `README.md` - Main project overview
- `AGENTS.md` - AI development team tracker
- `PROJECT_STRUCTURE.md` - This file

---

## 🗂️ WHAT'S NOT HERE (Moved to Archive_Projects)

**F:\Archive_Projects\Discord_Bot_Systems\**
- core/ (19+ bot cores)
- modules/ (23 bot modules)
- old_discord/ (legacy bot)
- data/ (bot databases)
- logs/ (bot logs)
- config/ (bot config)

**F:\Archive_Projects\Archive_Scanner\**
- Scanner tools
- Archive databases
- Scanning scripts

**F:\Archive_Projects\ (root)**
- dev_tools/ (development utilities)
- dev_logs/ (chat logs)
- Portfolio_Website/
- PlaneTracker_For_Fiancee/

---

## 🚀 QUICK START

**Run all Phase 1 tests:**
```bash
cd F:\Archive
py simulation\test_phase1_integration.py
```

**Test game balance:**
```bash
py simulation\test_game_balance.py
```

**Start game (when UI ready):**
```bash
py game.py
```

---

## 📊 PROJECT STATUS

**Phase 1:** ✅ COMPLETE (15 systems, 10/10 tests)  
**Phase 2:** ⏳ Design ready, awaiting implementation  
**Phase 3:** ⏳ Planned (UI, polish, Steam)

**Current Focus:** Phase 2 - Limbs & Loot

---

💾 **Clean, organized, ready to build!**

