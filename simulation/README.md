# Sim-Rancher Simulation Suite

## 🚀 Quick Start

**Main Launcher:**
```bash
cd simulation
launch_simulation.bat
```

**Direct Commands:**
```bash
# Infinite simulation (runs until Ctrl+C)
python infinite_simulation_engine.py

# Full simulation (5 minutes)
python full_simulation_engine.py

# Quick test (30 seconds)
python quick_test_sim.py
```

---

## 📁 Organized Folder Structure

```
simulation/
├── 📄 README.md                    # This documentation
├── 🚀 launch_simulation.bat        # Main launcher menu
├── 🌍 infinite_simulation_engine.py # Infinite simulation with day tracking
├── 🎮 full_simulation_engine.py    # 5-minute complete simulation
├── ⚡ quick_test_sim.py            # 30-second validation test
├── 📁 engines/                     # All simulation engines
├── 📁 tests/                       # Test files and validation
├── 📁 results/                     # All simulation results
├── 📁 batch_files/                 # Batch launcher files
├── 📁 demos/                       # Demo and example files
├── 📁 data/                        # Database files
├── 📁 logs/                        # Log files
└── 📁 archive/                     # Old versions
```

---

## 🌍 Simulation Engines

### **Infinite Simulation** (`infinite_simulation_engine.py`)
- **Runs indefinitely** until Ctrl+C
- **Day tracking**: 86,400 ticks = 1 simulated day
- **20 users** with different personalities
- **Real-time economy cycles** and world events
- **Daily statistics** and progress tracking

### **Full Simulation** (`full_simulation_engine.py`)
- **5-minute duration** (300 ticks)
- **Complete game experience**
- **20 users** with different types (Noob to Master)
- **Dynamic economy** and world events
- **Beautiful progress bars** and color coding

### **Quick Test** (`quick_test_sim.py`)
- **30-second validation** test
- **10 users** for quick functionality check
- **Basic features** testing
- **Fast feedback** for development

---

## 🎯 Features

### **Complete Game Experience**
- **Realistic user behavior** with personalities
- **Dynamic economy cycles** and global multiplier
- **World events** and economic trends
- **Entropy compression** with global scaling
- **User type progression** (Noob to Master)
- **Activity preferences** and cooldowns
- **Comprehensive statistics** and analytics
- **Beautiful visual output** with progress bars

### **Day Tracking System**
- **86,400 ticks = 1 simulated day** (24 hours)
- **Day progress bars** showing completion
- **Daily statistics** recorded for each day
- **Day completion celebrations** with summaries
- **Day-based world events** and economy cycles

### **User Types & Personalities**
- **Noob**: curious, cautious, learning (hunt, economy)
- **Casual**: relaxed, social, balanced (hunt, mod, economy)
- **Regular**: consistent, strategic, engaged (hunt, mod, economy)
- **Veteran**: experienced, efficient, helpful (mod, hunt, economy)
- **Expert**: optimized, competitive, knowledgeable (mod, economy, hunt)
- **Master**: legendary, innovative, influential (mod, economy, hunt)

### **Activity System**
- **Hunt**: 1-8 ticks based on personality (20-50 RP reward)
- **Mod**: 1-6 ticks based on user type (30-80 RP reward)
- **Economy**: 1-4 ticks (40-100 RP reward)
- **Entropy Compression**: Costs scale with global multiplier

### **Economy & World Events**
- **Global Multiplier**: Updates every 10 ticks
- **Economy Cycles**: Records all multiplier changes
- **World Events**: 10% chance per tick
  - 🌪️ Economic Collapse - Compression costs reduced!
  - 📈 Market Boom - Higher rewards for all activities!
  - ⚡ Energy Surge - Mod activities more efficient!
  - 🌿 Resource Abundance - Hunt activities more profitable!
  - 🔧 System Update - All activities temporarily boosted!
  - 🌍 Global Harmony - Balanced economy state!

---

## 📊 Output Files

### **Results Location**
- `results/` folder contains all simulation outputs
- `data/` folder contains database files
- `logs/` folder contains log files

### **Main Result Files**
- `infinite_simulation_results.json` - Infinite simulation data
- `full_simulation_results.json` - Full simulation data
- `quick_test_results.json` - Quick test data

### **Database Files**
- `data/infinite_simulation_mods.db` - Infinite simulation database
- `data/full_simulation_mods.db` - Full simulation database
- `data/quick_test_mods.db` - Quick test database

---

## 🎮 Usage Examples

### **Main Launcher**
```bash
cd simulation
launch_simulation.bat
```

### **Direct Python Commands**
```bash
# Infinite simulation
python infinite_simulation_engine.py

# Full simulation
python full_simulation_engine.py

# Quick test
python quick_test_sim.py
```

### **Batch Files**
```bash
# Infinite simulation
infinite_simulation.bat

# Full simulation
full_simulation.bat
```

---

## 🔧 Technical Details

### **Tick-Based Engine**
- **1 tick = 1 real second**
- **Bulk actions** run N ticks in 1 second
- **Exponential cost scaling** for multi-tick actions
- **Real-time processing** with threading

### **Day Tracking**
- **86,400 ticks = 1 simulated day**
- **Day progress bars** with visual indicators
- **Daily statistics** and completion tracking
- **Day-based events** and economy cycles

### **Database Integration**
- **SQLite databases** for persistence
- **Mod templates** and player profiles
- **Global statistics** and economy data
- **Transaction logging** for all activities

---

## 🎉 Ready to Run!

The simulation suite is **fully organized** and ready to demonstrate the complete Sim-Rancher experience with:

- ✅ **Infinite simulation** with day tracking
- ✅ **Full simulation** with complete game experience
- ✅ **Quick test** for fast validation
- ✅ **Organized folder structure** for easy navigation
- ✅ **Main launcher** for all simulation options
- ✅ **Comprehensive documentation** and examples

**Choose your simulation experience and watch the magic happen!** 🌍⚖️🎮 