# Simulacra Rancher

**A digital-themed idle defense / Tamagotchi hybrid game**

> Fight → Die → Graveyard → Harvest → Survive → Repeat

## 🎮 What Is This?

Simulacra Rancher is a resource management game where you:
- **Hatch drones** from loot boxes (100 cycles per box)
- **Assign jobs** (gathering, defending, training, researching)
- **Fight raids** (turn-based combat with RPS size advantage)
- **Harvest the dead** (RTS-style resource extraction from graveyard)
- **Research technologies** (discovery-gated, sacrificial costs, prestige bonuses)
- **Breed and train** drones to improve stats
- **Manage equipment** (maintenance costs, limb health)
- **Build structures** (exponential costs, passive bonuses)

**The only way to keep living is to keep fighting and harvesting the dead.**

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Flask (for web UI)

### Installation

```bash
# Clone the repository
git clone https://github.com/Nemeca99/Simulacra_rancher.git
cd Simulacra_rancher

# Install dependencies (if requirements.txt exists)
pip install flask flask-cors

# Run the game
python game.py
```

### Web UI

```bash
# Start the Flask server
python web_app.py

# Open browser to http://localhost:5000
```

## 📊 Game Systems

### Core Mechanics
- **Digital Resources:** Clock Cycles (currency), Bitcoins (crafting), Silicon (building/hatching)
- **RTS-Style Harvesting:** Dead drones are resource nodes - choose ONE resource type per drone
- **Pulse System:** Digital seasons with phase pools and cycle grants
- **Combat:** Turn-based with physical grabbability system (EVE-style fleet dynamics)
- **Research:** Discovery-gated tech tree with sacrificial costs and time-based progression

### Advanced Systems
- **Weaver System:** Enchantment maintenance (cycles + weavers required)
- **Alchemist System:** Overclock chip maintenance (strain-based risk/reward)
- **Breeding:** Small + Medium/Large template = offspring (small consumed)
- **Consumption:** Predators eat smalls or leave (starvation mechanic)
- **Training:** 1-24 hour sessions with stat progression and injury/death risk
- **Equipment:** Size-based limb system with maintenance costs

### Research System (Phases A-D)
- **Phase A:** Discovery-gated unlocks, sacrificial inputs, 24-hour timer
- **Phase B:** Research Efficiency (meta-prestige, 7-day timer, unlocks slots)
- **Phase C:** Salvage Research (manual resource conversion from graveyard)
- **Phase D:** Research Salvagers (auto-gathering job, 50% efficiency)

## 🎯 Current Status

**Version:** 2.1.0 (Phase 2 Physical Combat Complete)  
**Status:** Phase 1 + 1.5 + Phase 2 Physical Combat + Research Overhaul (A-D) Complete

### What Works
- ✅ All 19+ core systems functional
- ✅ Research system overhaul (discovery-gated, sacrificial costs)
- ✅ Salvage system (manual + auto-gathering)
- ✅ Physical combat system (EVE-style signature/tracking/evasion)
- ✅ Weaver/Alchemist maintenance systems
- ✅ Web UI with full game state display
- ✅ Save/Load system (SQLite)

### What's Next
- ⏳ Terminal UI improvements
- ⏳ Multiplayer features (Phase 2)
- ⏳ True Unique system (late-game)
- ⏳ Adventure system

## 📁 Project Structure

```
Simulacra_rancher/
├── game_systems/          # Core game code
│   ├── drone.py          # Drone class with equipment/inventory
│   ├── equipment.py      # Size classes, limbs, tiers
│   ├── gathering.py      # Inventory-based gathering
│   ├── resources.py      # Resource management
│   ├── jobs.py           # Job assignment system
│   ├── buildings.py      # Building types and bonuses
│   ├── combat.py         # Turn-based combat with RPS
│   ├── training.py        # Stat progression system
│   ├── research.py        # Tech tree (discovery-gated)
│   ├── salvage.py         # Manual salvage operations
│   ├── research_salvagers.py  # Auto-gathering job
│   └── game_state.py     # Main game loop controller
│
├── simulation/           # Test scripts
│   ├── test_phase1_integration.py
│   ├── test_phase_c_salvage.py
│   └── test_phase_d_research_salvagers.py
│
├── web/                  # Web UI
│   ├── static/
│   │   ├── index.html
│   │   ├── app.js
│   │   └── style.css
│   └── web_app.py        # Flask backend
│
├── docs/                 # Documentation
│   ├── CURRENT_GAME_STATUS.md
│   ├── GAME_DESIGN.md
│   └── AGENTS.md
│
├── game.py               # Main entry point (terminal)
└── README.md             # This file
```

## 🧪 Testing

```bash
# Run integration tests
python simulation/test_phase1_integration.py

# Test salvage system
python simulation/test_phase_c_salvage.py

# Test research salvagers
python simulation/test_phase_d_research_salvagers.py
```

## 📝 Development

See `AGENTS.md` for development history and architecture notes.

**Key Design Principles:**
- **Perturbation, not override:** Unique passives and enchantments are small nudges, not identity changes
- **Maintenance economy:** Everything requires ongoing work (cycles, workers, time)
- **Soft RPS triangle:** Size advantages are tendencies, not deterministic
- **Discovery-gated progression:** Advanced systems unlock through exploration

## 🎨 Game Design

**Core Loop:** Fight → Die → Graveyard → Harvest → Survive → Repeat

**Resource Philosophy:**
- Dead drones are resource nodes (like Tiberium in C&C)
- Each drone can be harvested ONCE for ONE resource type
- Choosing one resource discards the other two (strategic trade-off)

**Combat Philosophy:**
- EVE-style fleet dynamics (signature radius vs tracking vs application)
- Soft RPS triangle: Small → Large, Large → Medium, Medium → Small
- Physical grabbability system with limb-loss effects

## 📄 License

[Add your license here]

## 👤 Author

Nemeca99

---

**"Every system tested. Every mechanic balanced. Every file organized."** - Aria (Lead Developer)
