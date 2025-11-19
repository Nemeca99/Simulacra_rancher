# HARDWARE & SOFTWARE REFACTOR PLAN

## Overview
Refactoring Breeding → Hardware Assembly and Training → Software

## Key Changes

### 1. Hardware Assembly (replaces Breeding)
- **Input**: Small drone (head) + Torso limb + Arms limb + Legs limb (optional for large)
- **Output**: Medium/Large drone with head stats + part bonuses
- **Cost**: Cycles + Bitcoins (based on tier)
- **Time**: 5-10 minutes (based on tier)
- **Small drone**: CONSUMED (becomes the head permanently)

### 2. Software (replaces Training)
- Same mechanics, just rename
- Can train all drone types (small, medium, large)
- Upgrades the "brain" (head component)

### 3. Capture System
- Already provides limbs from raids
- Works with Hardware assembly
- Need to convert LimbLoot → Limb objects

## Implementation Steps

1. ✅ Created `hardware.py` with HardwareManager
2. ⏳ Replace `breed_drone` → `assemble_hardware` in game_state.py
3. ⏳ Add `_update_hardware` to update loop
4. ⏳ Update UI references (Breeding → Hardware)
5. ⏳ Rename Training → Software (terminology only)
6. ⏳ Update API endpoints
7. ⏳ Test and fix

## Files to Modify

- `game_systems/game_state.py` - Replace breeding with hardware
- `game_systems/hardware.py` - Already created
- `web_app.py` - Update API endpoints
- `web/static/app.js` - Update UI references
- `web/static/index.html` - Update UI text

## Notes

- Head stats = base stats (from small drone)
- Part bonuses = added to head stats
- All drones can work jobs
- Small drones can be heads OR work jobs (not restricted)

