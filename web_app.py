"""
Web Server for Simulacra Rancher
Flask backend serving game state via REST API
"""

from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import sys
from pathlib import Path
import io

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from game_systems.game_state import GameState
from game_systems.buildings import BuildingType
import threading
import time
from collections import deque

app = Flask(__name__, static_folder='web/static', static_url_path='')
CORS(app)  # Allow cross-origin requests (for local development)

# Disable caching for static files during development
@app.after_request
def add_no_cache_headers(response):
    """Add headers to prevent caching during development"""
    if app.debug:
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response

# Event log storage
event_log = deque(maxlen=200)

# Global game state (single instance for now)
game_state = None
game_lock = threading.Lock()
last_update_time = time.time()

def init_game():
    """Initialize game state"""
    global game_state
    game_state = GameState()
    # Try to load save
    save_path = Path("savegame.db")
    if save_path.exists():
        game_state.load_game(str(save_path))
    return game_state

def update_game_loop():
    """Background thread to update game state"""
    global game_state, last_update_time, event_log
    while True:
        if game_state:
            with game_lock:
                current_time = time.time()
                delta_time = current_time - last_update_time
                last_update_time = current_time
                # Capture print output for event log
                old_stdout = sys.stdout
                captured_output = io.StringIO()
                sys.stdout = captured_output
                try:
                    game_state.update(delta_time)
                finally:
                    sys.stdout = old_stdout
                    # Parse captured output for events
                    output = captured_output.getvalue()
                    if output.strip():
                        for line in output.strip().split('\n'):
                            if any(keyword in line for keyword in [
                                '[PULSE]', '[TRAINING]', '[COMBAT]', '[RAID]', '[GRAVEYARD]',
                                '[CONSUMPTION]', '[STARVATION]', '[WARNING]', '[RESEARCH]',
                                '[HARDWARE]', '[SYSTEM FAILURE]', '[+]', '[-]', '[~]',
                                '[GAME OVER]', '[DEFEAT]', '[VICTORY]'
                            ]):
                                event_log.append(line.strip())
        time.sleep(1.0 / 60.0)  # 60 FPS

# Initialize game
init_game()

# Start background update thread
update_thread = threading.Thread(target=update_game_loop, daemon=True)
update_thread.start()

@app.route('/api/game/state', methods=['GET'])
def get_game_state():
    """Get current game state"""
    with game_lock:
        stats = game_state.get_game_stats()
        # Ensure loot_box_pool is in stats
        stats['loot_box_pool'] = game_state.loot_box_pool
        return jsonify({
            'success': True,
            'stats': stats,
            'game_time': game_state.game_time
        })

@app.route('/api/game/actions/hatch', methods=['POST'])
def hatch_loot_box():
    """Open a loot box"""
    with game_lock:
        result = game_state.open_loot_box()
        if result:
            drone = result.get('drone')
            return jsonify({
                'success': True,
                'drone': {
                    'name': drone.name,
                    'rarity': drone.rarity.value if drone.rarity else 'normal',
                    'stats': {
                        'str': drone.stats.str,
                        'dex': drone.stats.dex,
                        'con': drone.stats.con,
                        'int': drone.stats.int,
                        'wis': drone.stats.wis,
                        'cha': drone.stats.cha
                    }
                },
                'bonuses': result.get('bonuses', [])
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Cannot afford loot box (need 100 cycles and 1 box)'
            }), 400

@app.route('/api/game/actions/save', methods=['POST'])
def save_game():
    """Save game"""
    with game_lock:
        game_state.save_game()
        return jsonify({'success': True, 'message': 'Game saved'})

@app.route('/api/game/buildings', methods=['GET'])
def get_buildings():
    """Get all building info"""
    with game_lock:
        buildings = {}
        for building_type in BuildingType:
            cost = game_state.building_manager.calculate_cost(building_type)
            count = game_state.building_manager.get_building_count(building_type)
            buildings[building_type.value] = {
                'cost': cost,
                'count': count,
                'type': building_type.value
            }
        return jsonify({'success': True, 'buildings': buildings})

@app.route('/api/game/buildings/<building_type>', methods=['POST'])
def purchase_building(building_type):
    """Purchase a building"""
    with game_lock:
        try:
            btype = BuildingType(building_type)
            success = game_state.purchase_building(btype)
            if success:
                return jsonify({'success': True, 'message': f'{building_type} purchased'})
            else:
                cost = game_state.building_manager.calculate_cost(btype)
                return jsonify({
                    'success': False,
                    'error': f'Cannot afford {building_type} (need {cost} cycles)'
                }), 400
        except ValueError:
            return jsonify({'success': False, 'error': 'Invalid building type'}), 400

@app.route('/api/game/drones', methods=['GET'])
def get_drones():
    """Get all drones"""
    with game_lock:
        drones = []
        for drone in game_state.drones:
            if drone.is_alive:
                # Get equipment info
                equipment_info = None
                if drone.equipment:
                    equipment_info = {
                        'size': drone.equipment.get_size().value if drone.equipment.get_size() else 'small',
                        'head': {
                            'type': drone.equipment.head.limb_type if drone.equipment.head else None,
                            'tier': drone.equipment.head.tier.value if (drone.equipment.head and drone.equipment.head.tier) else None,
                            'hp': drone.equipment.head.current_hp if drone.equipment.head else 0,
                            'max_hp': drone.equipment.head.max_hp if drone.equipment.head else 0
                        } if drone.equipment.head else None,
                        'torso': {
                            'type': drone.equipment.torso.limb_type if drone.equipment.torso else None,
                            'tier': drone.equipment.torso.tier.value if (drone.equipment.torso and drone.equipment.torso.tier) else None,
                            'hp': drone.equipment.torso.current_hp if drone.equipment.torso else 0,
                            'max_hp': drone.equipment.torso.max_hp if drone.equipment.torso else 0
                        } if drone.equipment.torso else None,
                        'arms': {
                            'type': drone.equipment.arms.limb_type if drone.equipment.arms else None,
                            'tier': drone.equipment.arms.tier.value if (drone.equipment.arms and drone.equipment.arms.tier) else None,
                            'hp': drone.equipment.arms.current_hp if drone.equipment.arms else 0,
                            'max_hp': drone.equipment.arms.max_hp if drone.equipment.arms else 0
                        } if drone.equipment.arms else None,
                        'legs': {
                            'type': drone.equipment.legs.limb_type if drone.equipment.legs else None,
                            'tier': drone.equipment.legs.tier.value if (drone.equipment.legs and drone.equipment.legs.tier) else None,
                            'hp': drone.equipment.legs.current_hp if drone.equipment.legs else 0,
                            'max_hp': drone.equipment.legs.max_hp if drone.equipment.legs else 0
                        } if drone.equipment.legs else None,
                        'stat_bonuses': drone.equipment.get_stat_bonuses() if hasattr(drone.equipment, 'get_stat_bonuses') else {}
                    }
                
                drones.append({
                    'id': drone.id,
                    'name': f"{drone.name}#{drone.unique_id.split('#')[1]}" if (drone.is_unique and drone.unique_id and '#' in drone.unique_id) else drone.name,
                    'job': drone.current_job or 'merchant',
                    'hp': drone.hp,
                    'max_hp': drone.max_hp,
                    'stats': {
                        'str': drone.stats.str,
                        'dex': drone.stats.dex,
                        'con': drone.stats.con,
                        'int': drone.stats.int,
                        'wis': drone.stats.wis,
                        'cha': drone.stats.cha
                    },
                    'rarity': drone.rarity.value if drone.rarity else 'normal',
                    'is_unique': drone.is_unique,
                    'unique_id': drone.unique_id,
                    'equipment': equipment_info,
                    'inventory': drone.inventory.copy() if drone.inventory else {},
                    'inventory_capacity': drone.get_inventory_capacity() if hasattr(drone, 'get_inventory_capacity') else 5,
                    'inventory_used': sum(drone.inventory.values()) if drone.inventory else 0,
                    'size': equipment_info['size'] if equipment_info else 'small',
                    'injury_debuff': drone.injury_debuff if hasattr(drone, 'injury_debuff') else 0,
                    'can_rename': drone.can_rename if hasattr(drone, 'can_rename') else False,
                    'can_train': drone.can_train if hasattr(drone, 'can_train') else False,
                    'is_wild': drone.is_wild if hasattr(drone, 'is_wild') else False
                })
        return jsonify({'success': True, 'drones': drones})

@app.route('/api/game/events', methods=['GET'])
def get_events():
    """Get event log"""
    return jsonify({
        'success': True,
        'events': list(event_log)
    })

@app.route('/api/game/research', methods=['GET'])
def get_research():
    """Get research tech tree and active research (Phase A: discovery-gated)"""
    with game_lock:
        from game_systems.research import ResearchSpeedup
        
        # Get discoveries
        discoveries = game_state.research_manager.discovery_tracker.get_discoveries()
        
        tech_tree = {}
        for tech_id, tech in game_state.research_manager.tech_tree.items():
            # Check visibility (discovery-gated)
            is_visible = game_state.research_manager.is_research_visible(tech_id)
            
            # Calculate speedup preview (if items were sacrificed)
            speedup_preview = {"time_reduction": 0.0, "cost_reduction": 0.0}
            if tech.sacrificial_inputs:
                # Preview with normal rarity items
                preview_items = []
                for item_type, qty in tech.sacrificial_inputs.items():
                    for _ in range(qty):
                        preview_items.append({"rarity": "normal"})
                speedup_preview = ResearchSpeedup.calculate_speedup(preview_items)
            
            tech_tree[tech_id] = {
                'id': tech.id,
                'name': tech.name,
                'description': tech.description,
                'category': tech.category.value,
                'base_cycles_cost': tech.base_cycles_cost,
                'base_research_duration': tech.base_research_duration,
                'discovery_requirements': tech.discovery_requirements,
                'sacrificial_inputs': tech.sacrificial_inputs,
                'prerequisites': tech.prerequisites,
                'researched': tech.researched,
                'is_visible': is_visible,
                'speedup_preview': speedup_preview,
                # Legacy fields
                'cycles_per_second': tech.cycles_per_second,
                'research_duration': tech.research_duration
            }
        
        active_research = None
        if game_state.research_manager.active_research:
            ar = game_state.research_manager.active_research
            tech = game_state.research_manager.tech_tree.get(ar.tech_id)
            progress_data = game_state.research_manager.get_research_progress()
            active_research = {
                'tech_id': ar.tech_id,
                'tech_name': tech.name if tech else ar.tech_id,
                'researcher_count': len(ar.researcher_ids),
                'time_remaining': ar.time_remaining,
                'effective_duration': ar.effective_duration,
                'cycles_spent': ar.cycles_spent,
                'effective_cost': ar.effective_cost,
                'is_paused': ar.is_paused,
                'progress': progress_data['progress'] if progress_data else 0,
                'sacrificed_items': ar.sacrificed_items,
                # Legacy fields
                'time_elapsed': ar.time_elapsed
            }
        
        research_stats = game_state.research_manager.get_research_stats()
        
        # Phase B: Include Research Efficiency info
        from game_systems.research import ResearchSpeedup
        max_slots = ResearchSpeedup.get_max_slots(game_state.research_manager.research_efficiency_level)
        
        # Phase C: Get salvage status
        salvage_status = game_state.salvage_manager.get_salvage_status()
        
        return jsonify({
            'success': True,
            'tech_tree': tech_tree,
            'active_research': active_research,
            'stats': research_stats,
            'discoveries': discoveries,
            'research_efficiency_level': game_state.research_manager.research_efficiency_level,
            'max_research_slots': max_slots,
            'salvage_unlocked': game_state.salvage_manager.is_unlocked(),
            'salvage_status': salvage_status
        })

@app.route('/api/game/research/start', methods=['POST'])
def start_research():
    """Start a research project (Phase A: requires sacrificed items)"""
    with game_lock:
        try:
            data = request.get_json()
            tech_id = data.get('tech_id')
            if not tech_id:
                return jsonify({'success': False, 'error': 'No tech_id provided'}), 400
            
            # Get sacrificed items (Phase A)
            sacrificed_items = data.get('sacrificed_items', [])
            # Example: [{"type": "drone", "rarity": "normal"}, {"type": "arms", "rarity": "rare"}]
            
            # Get researcher drones
            researcher_ids = []
            alive_drones = [d for d in game_state.drones if d.is_alive]
            for drone in alive_drones:
                if drone.current_job == 'research':
                    researcher_ids.append(drone.id)
            
            if not researcher_ids:
                return jsonify({'success': False, 'error': 'No researchers assigned'}), 400
            
            # Build available items dict for validation
            available_items = {}
            # TODO: Count available items from inventory/graveyard
            # For now, assume items are available if provided
            
            success, message = game_state.research_manager.start_research(
                tech_id, researcher_ids, sacrificed_items, game_state.game_time,
                available_items=available_items if available_items else None
            )
            
            if success:
                return jsonify({'success': True, 'message': message})
            else:
                return jsonify({'success': False, 'error': message}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/research/pause', methods=['POST'])
def pause_research():
    """Pause active research"""
    with game_lock:
        game_state.research_manager.pause_research()
        return jsonify({'success': True, 'message': 'Research paused'})

@app.route('/api/game/research/resume', methods=['POST'])
def resume_research():
    """Resume paused research"""
    with game_lock:
        game_state.research_manager.resume_research()
        return jsonify({'success': True, 'message': 'Research resumed'})

@app.route('/api/game/research/cancel', methods=['POST'])
def cancel_research():
    """Cancel active research"""
    with game_lock:
        game_state.research_manager.cancel_research()
        return jsonify({'success': True, 'message': 'Research cancelled'})

@app.route('/api/game/training', methods=['GET'])
def get_training():
    """Get active training sessions"""
    with game_lock:
        training_sessions = []
        for drone_id, session in game_state.training_manager.active_sessions.items():
            drone = game_state._get_drone_by_id(drone_id)
            if drone:
                info = game_state.training_manager.get_training_info(drone_id)
                training_sessions.append({
                    'drone_id': drone_id,
                    'drone_name': f"{drone.name}#{drone.unique_id.split('#')[1]}" if (drone.is_unique and drone.unique_id and '#' in drone.unique_id) else drone.name,
                    'stats': info['stats'],
                    'hours_committed': info['hours_committed'],
                    'hours_elapsed': info['hours_elapsed'],
                    'completion': info['completion'],
                    'stat_chance': info['stat_chance'],
                    'injury_chance': info['injury_chance'],
                    'death_chance': info['death_chance']
                })
        
        return jsonify({
            'success': True,
            'sessions': training_sessions
        })

@app.route('/api/game/training/start', methods=['POST'])
def start_training():
    """Start a training session"""
    with game_lock:
        try:
            data = request.get_json()
            drone_id = data.get('drone_id')
            stats = data.get('stats', [])
            hours = data.get('hours', 1)
            
            if not drone_id:
                return jsonify({'success': False, 'error': 'No drone_id provided'}), 400
            
            from game_systems.training import TrainingStat
            stat_enums = [TrainingStat(s.upper()) for s in stats if s.upper() in [e.value for e in TrainingStat]]
            
            if not stat_enums:
                return jsonify({'success': False, 'error': 'No valid stats provided'}), 400
            
            success = game_state.training_manager.start_training(drone_id, stat_enums, hours)
            
            if success:
                return jsonify({'success': True, 'message': 'Training started'})
            else:
                return jsonify({'success': False, 'error': 'Cannot start training (already training or invalid)'}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/training/cancel', methods=['POST'])
def cancel_training():
    """Cancel a training session"""
    with game_lock:
        try:
            data = request.get_json()
            drone_id = data.get('drone_id')
            
            if not drone_id:
                return jsonify({'success': False, 'error': 'No drone_id provided'}), 400
            
            session = game_state.training_manager.cancel_training(drone_id)
            if session:
                return jsonify({'success': True, 'message': 'Training cancelled'})
            else:
                return jsonify({'success': False, 'error': 'No active training session'}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/equipment/maintenance', methods=['GET'])
def get_equipment_maintenance():
    """Get equipment maintenance costs and per-drone breakdown"""
    with game_lock:
        alive_drones = [d for d in game_state.drones if d.is_alive]
        
        # Calculate total maintenance
        pulse_mult = game_state.pulse_manager.get_equipment_maintenance_multiplier()
        total_maintenance_per_day = 0.0
        total_maintenance_per_minute = 0.0
        total_equipment_value = 0.0
        
        per_drone = []
        for drone in alive_drones:
            if drone.equipment:
                equipment_value = drone.equipment.get_total_value()
                total_equipment_value += equipment_value
                
                # Calculate maintenance for this drone (3% per day)
                daily_cost = equipment_value * 0.03
                minute_cost = daily_cost / 1440.0  # 1440 minutes per day
                hour_cost = daily_cost / 24.0
                
                # Apply pulse multiplier
                daily_cost_pulse = daily_cost * pulse_mult
                minute_cost_pulse = minute_cost * pulse_mult
                hour_cost_pulse = hour_cost * pulse_mult
                
                total_maintenance_per_day += daily_cost_pulse
                total_maintenance_per_minute += minute_cost_pulse
                
                # Check equipment health
                equipment_health = {}
                total_hp = 0
                max_hp = 0
                is_damaged = False
                is_destroyed = False
                
                if drone.equipment.head:
                    total_hp += drone.equipment.head.current_hp
                    max_hp += drone.equipment.head.max_hp
                    if drone.equipment.head.is_damaged():
                        is_damaged = True
                    if drone.equipment.head.is_destroyed():
                        is_destroyed = True
                    equipment_health['head'] = {
                        'current': drone.equipment.head.current_hp,
                        'max': drone.equipment.head.max_hp,
                        'percent': (drone.equipment.head.current_hp / drone.equipment.head.max_hp * 100) if drone.equipment.head.max_hp > 0 else 0
                    }
                
                if drone.equipment.torso:
                    total_hp += drone.equipment.torso.current_hp
                    max_hp += drone.equipment.torso.max_hp
                    if drone.equipment.torso.is_damaged():
                        is_damaged = True
                    if drone.equipment.torso.is_destroyed():
                        is_destroyed = True
                    equipment_health['torso'] = {
                        'current': drone.equipment.torso.current_hp,
                        'max': drone.equipment.torso.max_hp,
                        'percent': (drone.equipment.torso.current_hp / drone.equipment.torso.max_hp * 100) if drone.equipment.torso.max_hp > 0 else 0
                    }
                
                if drone.equipment.arms:
                    total_hp += drone.equipment.arms.current_hp
                    max_hp += drone.equipment.arms.max_hp
                    if drone.equipment.arms.is_damaged():
                        is_damaged = True
                    if drone.equipment.arms.is_destroyed():
                        is_destroyed = True
                    equipment_health['arms'] = {
                        'current': drone.equipment.arms.current_hp,
                        'max': drone.equipment.arms.max_hp,
                        'percent': (drone.equipment.arms.current_hp / drone.equipment.arms.max_hp * 100) if drone.equipment.arms.max_hp > 0 else 0
                    }
                
                if drone.equipment.legs:
                    total_hp += drone.equipment.legs.current_hp
                    max_hp += drone.equipment.legs.max_hp
                    if drone.equipment.legs.is_damaged():
                        is_damaged = True
                    if drone.equipment.legs.is_destroyed():
                        is_destroyed = True
                    equipment_health['legs'] = {
                        'current': drone.equipment.legs.current_hp,
                        'max': drone.equipment.legs.max_hp,
                        'percent': (drone.equipment.legs.current_hp / drone.equipment.legs.max_hp * 100) if drone.equipment.legs.max_hp > 0 else 0
                    }
                
                health_percent = (total_hp / max_hp * 100) if max_hp > 0 else 100
                
                per_drone.append({
                    'drone_id': drone.id,
                    'name': drone.name,
                    'equipment_value': equipment_value,
                    'maintenance_per_day': daily_cost_pulse,
                    'maintenance_per_hour': hour_cost_pulse,
                    'maintenance_per_minute': minute_cost_pulse,
                    'equipment_health': equipment_health,
                    'total_hp': total_hp,
                    'max_hp': max_hp,
                    'health_percent': health_percent,
                    'is_damaged': is_damaged,
                    'is_destroyed': is_destroyed,
                })
        
        # Check if we can afford maintenance
        current_cycles = game_state.resource_manager.storage.cycles
        can_afford = current_cycles >= total_maintenance_per_minute
        
        return jsonify({
            'success': True,
            'total_equipment_value': total_equipment_value,
            'total_maintenance_per_day': total_maintenance_per_day,
            'total_maintenance_per_hour': total_maintenance_per_day / 24.0,
            'total_maintenance_per_minute': total_maintenance_per_minute,
            'pulse_multiplier': pulse_mult,
            'pulse_phase': game_state.pulse_manager.get_current_phase().value,
            'current_cycles': current_cycles,
            'can_afford': can_afford,
            'per_drone': per_drone,
        })

@app.route('/api/game/graveyard', methods=['GET'])
def get_graveyard():
    """Get graveyard stats and dead drones list"""
    with game_lock:
        from game_systems.graveyard import ResourceType
        
        stats = game_state.graveyard_manager.get_graveyard_stats()
        
        # Get individual dead drones for UI
        dead_drones = []
        for dead_drone in game_state.graveyard_manager.dead_drones:
            # Determine which resource type is being harvested (based on gatherer jobs)
            # This is informational - actual harvesting happens automatically
            currently_harvesting = None
            cycle_gatherers = [d for d in game_state.drones if d.is_alive and d.current_job == 'gatherer_cycles']
            bitcoin_gatherers = [d for d in game_state.drones if d.is_alive and d.current_job == 'gatherer_bitcoins']
            silicon_gatherers = [d for d in game_state.drones if d.is_alive and d.current_job == 'gatherer_silicon']
            
            # If harvested, show what was extracted
            if dead_drone.is_harvested():
                currently_harvesting = dead_drone.extracted_resource_type.value if dead_drone.extracted_resource_type else None
            # Otherwise, show what would be harvested based on gatherer assignments
            elif not dead_drone.is_harvested():
                if len(cycle_gatherers) > 0:
                    currently_harvesting = 'cycles'
                elif len(bitcoin_gatherers) > 0:
                    currently_harvesting = 'bitcoins'
                elif len(silicon_gatherers) > 0:
                    currently_harvesting = 'silicon'
            
            dead_drones.append({
                'id': dead_drone.drone_id,
                'name': dead_drone.name,
                'size': dead_drone.size,
                'rarity': dead_drone.rarity or 'wild',
                'resource_yield': dead_drone.resource_yield,
                'is_harvested': dead_drone.is_harvested(),
                'extracted_resource_type': dead_drone.extracted_resource_type.value if dead_drone.extracted_resource_type else None,
                'currently_harvesting': currently_harvesting,
                'time_in_graveyard': dead_drone.time_in_graveyard,
                'decay_time': dead_drone.decay_time,
                'decay_progress': (dead_drone.time_in_graveyard / dead_drone.decay_time * 100) if dead_drone.decay_time > 0 else 0,
                # Potential resources if harvested as each type
                'potential_cycles': dead_drone.resource_yield / 1.0 if not dead_drone.is_harvested() else 0,
                'potential_bitcoins': dead_drone.resource_yield / 2.0 if not dead_drone.is_harvested() else 0,
                'potential_silicon': dead_drone.resource_yield / 3.0 if not dead_drone.is_harvested() else 0,
            })
        
        return jsonify({
            'success': True,
            'stats': {
                'dead_drones': stats.get('total_dead', 0),
                'harvestable': stats.get('available_for_harvest', 0),
                'total_value': stats.get('total_resource_yield', 0),
                'potential_cycles': stats.get('potential_cycles', 0),
                'potential_bitcoins': stats.get('potential_bitcoins', 0),
                'potential_silicon': stats.get('potential_silicon', 0),
            },
            'dead_drones': dead_drones
        })

@app.route('/api/game/combat', methods=['GET'])
def get_combat():
    """Get combat status with physical combat details"""
    with game_lock:
        if game_state.active_combat:
            combat = game_state.active_combat
            resolver = game_state.combat_resolver
            
            # Calculate physical combat stats for each matchup
            physical_stats = []
            if combat.defenders and combat.raiders:
                # Sample a few matchups to show physical system
                for raider in combat.raiders[:3]:  # Show first 3 raiders
                    for defender in combat.defenders[:2]:  # vs first 2 defenders
                        hit_chance = resolver.calculate_hit_chance(raider, defender)
                        signature = resolver._get_signature_radius(defender.size)
                        tracking = resolver._get_tracking_ability(raider.size)
                        evasion = resolver._get_base_evasion(defender.size)
                        
                        physical_stats.append({
                            'raider_name': raider.name,
                            'raider_size': raider.size,
                            'defender_name': defender.name,
                            'defender_size': defender.size,
                            'hit_chance': hit_chance,
                            'signature_radius': signature,
                            'tracking_ability': tracking,
                            'base_evasion': evasion
                        })
            
            return jsonify({
                'success': True,
                'active': True,
                'turn': combat.turn,
                'is_paused': combat.is_paused,
                'defenders': len(combat.defenders),
                'raiders': len(combat.raiders),
                'defender_hp': sum(f.hp for f in combat.defenders),
                'raider_hp': sum(f.hp for f in combat.raiders),
                'physical_stats': physical_stats
            })
        else:
            return jsonify({
                'success': True,
                'active': False,
                'raids_queued': len(game_state.raid_queue),
                'raids_enabled': game_state.raids_enabled
            })

@app.route('/api/game/combat/pause', methods=['POST'])
def pause_combat():
    """Pause active combat"""
    with game_lock:
        if game_state.active_combat:
            game_state.active_combat.is_paused = True
            return jsonify({'success': True, 'message': 'Combat paused'})
        return jsonify({'success': False, 'error': 'No active combat'}), 400

@app.route('/api/game/combat/resume', methods=['POST'])
def resume_combat():
    """Resume paused combat"""
    with game_lock:
        if game_state.active_combat:
            game_state.active_combat.is_paused = False
            return jsonify({'success': True, 'message': 'Combat resumed'})
        return jsonify({'success': False, 'error': 'No active combat'}), 400

@app.route('/api/game/hardware/calculate', methods=['POST'])
def calculate_hardware_cost():
    """Calculate hardware assembly cost and time for preview"""
    with game_lock:
        try:
            data = request.get_json()
            head_drone_id = data.get('head_drone_id')
            torso_limb_loot_id = data.get('torso_limb_loot_id')
            arms_limb_loot_id = data.get('arms_limb_loot_id')
            legs_limb_loot_id = data.get('legs_limb_loot_id')
            
            if not head_drone_id:
                return jsonify({'success': False, 'error': 'Missing head drone ID'}), 400
            
            head_drone = game_state._get_drone_by_id(head_drone_id)
            if not head_drone:
                return jsonify({'success': False, 'error': 'Head drone not found'}), 400
            
            # Get limbs from capture inventory (parse ID format: "limb_type_size_tier_index")
            torso_limb = None
            arms_limb = None
            legs_limb = None
            
            if torso_limb_loot_id:
                try:
                    parts = torso_limb_loot_id.split('_')
                    if len(parts) >= 4:
                        limb_type = parts[0]
                        size = parts[1]
                        tier = parts[2]
                        index = int(parts[3])
                        
                        matching = [l for l in game_state.capture_manager.limb_inventory 
                                   if l.limb_type == limb_type and l.size == size and l.tier == tier]
                        if index < len(matching):
                            torso_limb = game_state.hardware_manager.limb_loot_to_limb(matching[index])
                except (ValueError, IndexError):
                    pass
            
            if arms_limb_loot_id:
                try:
                    parts = arms_limb_loot_id.split('_')
                    if len(parts) >= 4:
                        limb_type = parts[0]
                        size = parts[1]
                        tier = parts[2]
                        index = int(parts[3])
                        
                        matching = [l for l in game_state.capture_manager.limb_inventory 
                                   if l.limb_type == limb_type and l.size == size and l.tier == tier]
                        if index < len(matching):
                            arms_limb = game_state.hardware_manager.limb_loot_to_limb(matching[index])
                except (ValueError, IndexError):
                    pass
            
            if legs_limb_loot_id:
                try:
                    parts = legs_limb_loot_id.split('_')
                    if len(parts) >= 4:
                        limb_type = parts[0]
                        size = parts[1]
                        tier = parts[2]
                        index = int(parts[3])
                        
                        matching = [l for l in game_state.capture_manager.limb_inventory 
                                   if l.limb_type == limb_type and l.size == size and l.tier == tier]
                        if index < len(matching):
                            legs_limb = game_state.hardware_manager.limb_loot_to_limb(matching[index])
                except (ValueError, IndexError):
                    pass
            
            if not torso_limb or not arms_limb:
                return jsonify({'success': False, 'error': 'Missing required limbs'}), 400
            
            # Calculate costs
            costs = game_state.hardware_manager.calculate_assembly_cost(
                head_drone, torso_limb, arms_limb, legs_limb
            )
            
            # Check if can afford
            can_afford = (game_state.resource_manager.storage.cycles >= costs['cycles'] and
                         game_state.resource_manager.storage.bitcoins >= costs['bitcoins'])
            
            return jsonify({
                'success': True,
                'cycles_cost': costs['cycles'],
                'bitcoins_cost': costs['bitcoins'],
                'time_seconds': costs['time'],
                'time_minutes': costs['time'] / 60.0,
                'can_afford': can_afford,
                'target_size': 'large' if legs_limb else 'medium'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/settings', methods=['GET'])
def get_settings():
    """Get game settings"""
    with game_lock:
        return jsonify({
            'success': True,
            'raids_enabled': game_state.raids_enabled,
            'auto_save_interval': game_state.auto_save_interval,
            'loot_box_pool': game_state.loot_box_pool,
            'loot_box_timer': game_state.loot_box_timer,
            'loot_box_interval': game_state.loot_box_interval,
            'total_cycles_sunk': game_state.total_cycles_sunk
        })

@app.route('/api/game/settings/raids', methods=['POST'])
def toggle_raids():
    """Toggle raids on/off"""
    with game_lock:
        try:
            data = request.get_json()
            enabled = data.get('enabled', True)
            game_state.raids_enabled = enabled
            return jsonify({
                'success': True,
                'raids_enabled': game_state.raids_enabled,
                'message': 'Raids ' + ('enabled' if enabled else 'disabled')
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/drones/<drone_id>/sell', methods=['POST'])
def sell_drone(drone_id):
    """Sell a drone for 25% of its total value"""
    with game_lock:
        try:
            result = game_state.sell_drone(drone_id)
            if result:
                return jsonify({
                    'success': True,
                    'message': f'Sold {result["drone_name"]} for {result["value"]:.0f} cycles',
                    'value': result['value']
                })
            else:
                return jsonify({'success': False, 'error': 'Failed to sell drone'}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/drones/<drone_id>/rename', methods=['POST'])
def rename_drone(drone_id):
    """Rename a drone (only small drones can be renamed)"""
    with game_lock:
        try:
            data = request.get_json()
            new_name = data.get('name', '').strip()
            
            if not new_name:
                return jsonify({'success': False, 'error': 'Name cannot be empty'}), 400
            
            drone = game_state._get_drone_by_id(drone_id)
            if not drone:
                return jsonify({'success': False, 'error': 'Drone not found'}), 400
            
            if not drone.is_alive:
                return jsonify({'success': False, 'error': 'Cannot rename dead drone'}), 400
            
            if not drone.can_rename:
                return jsonify({'success': False, 'error': 'This drone cannot be renamed (wild drones are locked)'}), 400
            
            old_name = drone.name
            drone.name = new_name
            
            return jsonify({
                'success': True,
                'message': f'Renamed {old_name} to {new_name}',
                'new_name': new_name
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/crafting', methods=['GET'])
def get_crafting():
    """Get crafting queue and recipes"""
    with game_lock:
        # Get queue
        queue = []
        for craft in game_state.crafting_manager.queue:
            queue.append({
                'recipe_id': craft.recipe.id,
                'recipe_name': craft.recipe.name,
                'time_remaining': craft.time_remaining,
                'progress': ((craft.recipe.base_duration - craft.time_remaining) / craft.recipe.base_duration * 100) if craft.recipe.base_duration > 0 else 0
            })
        
        # Get recipes
        recipes = {}
        for recipe_id, recipe in game_state.crafting_manager.recipes.items():
            recipes[recipe_id] = {
                'id': recipe.id,
                'name': recipe.name,
                'limb_type': recipe.limb_type,
                'size': recipe.size.value,
                'tier': recipe.tier.value,
                'base_duration': recipe.base_duration,
                'bitcoins': recipe.bitcoins,
                'silicon': recipe.silicon,
                'xp_reward': recipe.xp_reward
            }
        
        # Get completed items
        completed = []
        for limb in game_state.crafting_manager.completed_items:
            completed.append({
                'name': limb.name,
                'limb_type': limb.limb_type.value if hasattr(limb.limb_type, 'value') else str(limb.limb_type),
                'tier': limb.tier.value if (limb.tier and hasattr(limb.tier, 'value')) else str(limb.tier) if limb.tier else None,
                'size': limb.size.value if hasattr(limb.size, 'value') else str(limb.size),
                'hp': limb.current_hp,
                'max_hp': limb.max_hp
            })
        
        # Get smith info
        smiths = [d for d in game_state.drones if d.is_alive and d.current_job == 'smith']
        smith_count = len(smiths)
        smith_level = game_state.job_xp_manager.get_level("smith") if hasattr(game_state.job_xp_manager, 'get_level') else 1
        
        return jsonify({
            'success': True,
            'queue': queue,
            'recipes': recipes,
            'completed': completed,
            'smith_count': smith_count,
            'smith_level': smith_level,
            'max_queue': game_state.crafting_manager.max_queue_base + smith_count
        })

@app.route('/api/game/crafting/start', methods=['POST'])
def start_crafting():
    """Start crafting a recipe"""
    with game_lock:
        try:
            data = request.get_json()
            recipe_id = data.get('recipe_id')
            
            if not recipe_id:
                return jsonify({'success': False, 'error': 'No recipe_id provided'}), 400
            
            smiths = [d for d in game_state.drones if d.is_alive and d.current_job == 'smith']
            smith_count = len(smiths)
            smith_level = game_state.job_xp_manager.get_level("smith") if hasattr(game_state.job_xp_manager, 'get_level') else 1
            
            success, message = game_state.crafting_manager.start_craft(
                recipe_id, smith_count, smith_level, game_state.resource_manager
            )
            
            if success:
                return jsonify({'success': True, 'message': message})
            else:
                return jsonify({'success': False, 'error': message}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/capture', methods=['GET'])
def get_capture():
    """Get capture system status and limb inventory"""
    with game_lock:
        # Get limb inventory
        limb_inventory = []
        for loot in game_state.capture_manager.limb_inventory:
            limb_inventory.append({
                'limb_type': loot.limb_type,
                'size': loot.size,
                'tier': loot.tier,
                'from_raid': loot.from_raid
            })
        
        # Get capture status
        status = game_state.capture_manager.get_capture_status()
        summary = game_state.capture_manager.get_loot_summary()
        
        return jsonify({
            'success': True,
            'limb_inventory': limb_inventory,
            'status': status,
            'summary': summary
        })

@app.route('/api/game/capture/assemble', methods=['POST'])
def assemble_captured_drone():
    """Assemble a captured drone from limbs"""
    with game_lock:
        try:
            data = request.get_json()
            size = data.get('size')  # "medium" or "large"
            
            if not size or size not in ['medium', 'large']:
                return jsonify({'success': False, 'error': 'Invalid size (must be medium or large)'}), 400
            
            capture_data = game_state.capture_manager.assemble_drone(size)
            
            if not capture_data:
                return jsonify({'success': False, 'error': f'Cannot capture {size} drone - missing required limbs'}), 400
            
            # Create the captured drone
            result = game_state._create_captured_drone(capture_data)
            
            if result:
                return jsonify({
                    'success': True,
                    'message': f'Captured {size} drone: {result.name}',
                    'drone_id': result.id,
                    'drone_name': result.name
                })
            else:
                return jsonify({'success': False, 'error': 'Failed to create captured drone'}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/uniques', methods=['GET'])
def get_uniques():
    """Get all Unique drones and slots"""
    with game_lock:
        # Get all unique drones
        unique_drones = []
        for drone in game_state.drones:
            if drone.is_unique and drone.is_alive:
                unique_drones.append({
                    'id': drone.id,
                    'unique_id': drone.unique_id,
                        'name': f"{drone.name}#{drone.unique_id.split('#')[1]}" if (drone.is_unique and drone.unique_id and '#' in drone.unique_id) else drone.name,
                    'stats': drone.stats,
                    'hp': drone.hp,
                    'max_hp': drone.max_hp,
                    'job': drone.current_job,
                    'passives': drone.unique_passives or []
                })
        
        # Get slot assignments
        slots = {}
        from game_systems.unique_drone import UniqueSlotArea
        for area in UniqueSlotArea:
            slot = game_state.unique_drone_manager.unique_slots[area]
            slot_data = {
                'area': area.value,
                'occupied': slot.unique_drone_id is not None,
                'unique_drone_id': slot.unique_drone_id
            }
            
            # Get bonuses if occupied
            if slot.unique_drone_id:
                unique_passives = {}
                for drone in game_state.drones:
                    if drone.id == slot.unique_drone_id and drone.unique_passives:
                        unique_passives[drone.unique_id] = drone.unique_passives
                
                drone_id_to_unique_id = {}
                for drone in game_state.drones:
                    if drone.is_unique and drone.unique_id:
                        drone_id_to_unique_id[drone.id] = drone.unique_id
                
                bonuses = game_state.unique_drone_manager.get_slot_bonuses(
                    area, unique_passives, drone_id_to_unique_id
                )
                slot_data['bonuses'] = bonuses
            
            slots[area.value] = slot_data
        
        # Get memorialized
        memorialized = []
        for memorial in game_state.unique_drone_manager.memorialized_uniques:
            memorialized.append({
                'unique_id': memorial.unique_id,
                'name': memorial.name,
                'date_died': memorial.date_died,
                'cause_of_death': memorial.cause_of_death,
                'stats_at_death': memorial.stats_at_death
            })
        
        return jsonify({
            'success': True,
            'unique_drones': unique_drones,
            'slots': slots,
            'memorialized': memorialized
        })

@app.route('/api/game/uniques/slot/place', methods=['POST'])
def place_unique_in_slot():
    """Place a Unique drone in a slot"""
    with game_lock:
        try:
            data = request.get_json()
            unique_drone_id = data.get('unique_drone_id')
            area = data.get('area')
            
            if not unique_drone_id or not area:
                return jsonify({'success': False, 'error': 'Missing parameters'}), 400
            
            result = game_state.place_unique_in_slot(unique_drone_id, area)
            return jsonify(result)
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/uniques/slot/remove', methods=['POST'])
def remove_unique_from_slot():
    """Remove Unique drone from a slot"""
    with game_lock:
        try:
            data = request.get_json()
            area = data.get('area')
            
            if not area:
                return jsonify({'success': False, 'error': 'Missing area parameter'}), 400
            
            result = game_state.remove_unique_from_slot(area)
            return jsonify(result)
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/uniques/pending-death', methods=['GET'])
def get_pending_unique_death():
    """Check if there's a pending Unique death that needs player choice"""
    with game_lock:
        # Check for dead Unique drones that haven't been processed
        for drone in game_state.drones:
            if drone.is_unique and not drone.is_alive and drone.unique_id:
                # Check if already processed (not in graveyard and not memorialized)
                is_memorialized = any(m.unique_id == drone.unique_id 
                                    for m in game_state.unique_drone_manager.memorialized_uniques)
                
                if not is_memorialized:
                    # Calculate value for preview
                    total_value = game_state.calculate_drone_value(drone)
                    recycle_reward = total_value * 10.0
                    
                    return jsonify({
                        'success': True,
                        'has_pending': True,
                        'unique_id': drone.unique_id,
                        'name': f"{drone.name}#{drone.unique_id.split('#')[1]}" if (drone.unique_id and '#' in drone.unique_id) else drone.name,
                        'recycle_reward': recycle_reward,
                        'cause_of_death': 'unknown'  # Could be tracked better
                    })
        
        return jsonify({
            'success': True,
            'has_pending': False
        })

@app.route('/api/game/uniques/death/choice', methods=['POST'])
def handle_unique_death_choice():
    """Handle Unique drone death choice (recycle or memorialize)"""
    with game_lock:
        try:
            data = request.get_json()
            unique_drone_id = data.get('unique_drone_id')
            choice = data.get('choice')  # "recycle" or "memorialize"
            cause_of_death = data.get('cause_of_death', 'unknown')
            
            if not unique_drone_id or not choice:
                return jsonify({'success': False, 'error': 'Missing parameters'}), 400
            
            result = game_state.handle_unique_death(unique_drone_id, choice, cause_of_death)
            if result:
                return jsonify(result)
            else:
                return jsonify({'success': False, 'error': 'Failed to process Unique death'}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/hardware/assemble', methods=['POST'])
def assemble_hardware():
    """Start hardware assembly"""
    with game_lock:
        try:
            data = request.get_json()
            head_drone_id = data.get('head_drone_id')
            torso_limb_loot_id = data.get('torso_limb_loot_id')
            arms_limb_loot_id = data.get('arms_limb_loot_id')
            legs_limb_loot_id = data.get('legs_limb_loot_id')
            
            if not head_drone_id:
                return jsonify({'success': False, 'error': 'Missing head drone ID'}), 400
            
            success, error = game_state.assemble_hardware(
                head_drone_id=head_drone_id,
                torso_limb_loot_id=torso_limb_loot_id,
                arms_limb_loot_id=arms_limb_loot_id,
                legs_limb_loot_id=legs_limb_loot_id
            )
            
            if success:
                return jsonify({
                    'success': True,
                    'message': 'Hardware assembly started!'
                })
            else:
                return jsonify({'success': False, 'error': error or 'Assembly failed'}), 400
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/game/hardware', methods=['GET'])
def get_hardware_status():
    """Get active hardware assemblies"""
    with game_lock:
        assemblies = []
        for assembly in game_state.hardware_manager.active_assemblies:
            head_drone = game_state._get_drone_by_id(assembly.head_drone_id)
            assemblies.append({
                'head_drone_id': assembly.head_drone_id,
                'head_drone_name': head_drone.name if head_drone else 'Unknown',
                'target_size': assembly.target_size.value,
                'time_remaining': assembly.time_remaining,
                'total_time': assembly.total_time,
                'progress': ((assembly.total_time - assembly.time_remaining) / assembly.total_time * 100) if assembly.total_time > 0 else 0,
                'cycles_cost': assembly.cycles_cost,
                'bitcoins_cost': assembly.bitcoins_cost,
            })
        
        return jsonify({
            'success': True,
            'assemblies': assemblies
        })

@app.route('/api/game/weaver', methods=['GET'])
def get_weaver_status():
    """Get Weaver system status and enchantments"""
    with game_lock:
        alive_drones = [d for d in game_state.drones if d.is_alive]
        weaver_count = len([d for d in alive_drones if d.current_job == 'weaver'])
        
        # Get efficiency metrics
        weaver_efficiency = game_state.weaver_manager.get_weaver_efficiency(weaver_count)
        cycle_income_per_second = game_state.resource_manager.get_cycle_income_per_second(alive_drones)
        cycle_efficiency = game_state.weaver_manager.get_cycle_efficiency(cycle_income_per_second)
        system_efficiency = min(weaver_efficiency, cycle_efficiency)
        
        # Get maintenance status
        maintenance_status = game_state.weaver_manager.get_maintenance_status()
        
        # Get detailed enchantment list
        enchantments_list = []
        for enchanted_limb in game_state.weaver_manager.enchanted_limbs:
            for enchantment in enchanted_limb.enchantments:
                enchantments_list.append({
                    'enchantment_type': enchantment.enchantment_type.value if hasattr(enchantment.enchantment_type, 'value') else str(enchantment.enchantment_type),
                    'is_maintained': enchantment.is_maintained,
                    'drift_level': getattr(enchantment, 'drift_level', 0.0),
                    'entropy_level': getattr(enchantment, 'entropy_level', 0.0),
                    'weavers_required': enchantment.weavers_required
                })
        
        maintenance_status['enchantments'] = enchantments_list
        maintenance_status['total'] = maintenance_status.get('total_enchantments', 0)
        maintenance_status['fading'] = maintenance_status.get('faded', 0)
        
        # Get worker specializations
        weaver_ids = [d.id for d in alive_drones if d.current_job == 'weaver']
        weaver_specializations = {}
        for weaver_id in weaver_ids:
            specialization = game_state.weaver_manager.weaver_specializations.get(weaver_id)
            if specialization:
                drone = game_state._get_drone_by_id(weaver_id)
                if drone:
                    weaver_specializations[weaver_id] = {
                        'name': drone.name,
                        'specialization': specialization
                    }
        
        return jsonify({
            'success': True,
            'weaver_count': weaver_count,
            'weaver_efficiency': weaver_efficiency,
            'cycle_efficiency': cycle_efficiency,
            'system_efficiency': system_efficiency,
            'maintenance_status': maintenance_status,
            'specializations': weaver_specializations
        })

@app.route('/api/game/alchemist', methods=['GET'])
def get_alchemist_status():
    """Get Alchemist system status and overclocks"""
    with game_lock:
        alive_drones = [d for d in game_state.drones if d.is_alive]
        alchemist_count = len([d for d in alive_drones if d.current_job == 'alchemist'])
        
        # Get efficiency metrics
        alchemist_efficiency = game_state.alchemist_manager.get_alchemist_efficiency(alchemist_count)
        cycle_income_per_second = game_state.resource_manager.get_cycle_income_per_second(alive_drones)
        cycle_efficiency = game_state.alchemist_manager.get_cycle_efficiency(cycle_income_per_second)
        system_efficiency = min(alchemist_efficiency, cycle_efficiency)
        
        # Get maintenance status
        maintenance_status = game_state.alchemist_manager.get_maintenance_status()
        
        # Get detailed overclock list
        overclocks_list = []
        for overclocked_limb in game_state.alchemist_manager.overclocked_limbs:
            if overclocked_limb.overclock:
                overclocks_list.append({
                    'rarity': overclocked_limb.overclock.rarity.value if hasattr(overclocked_limb.overclock.rarity, 'value') else str(overclocked_limb.overclock.rarity),
                    'stat_type': overclocked_limb.overclock.stat_type,
                    'is_maintained': overclocked_limb.overclock.is_maintained,
                    'strain_level': getattr(overclocked_limb.overclock, 'strain_level', 0.0),
                    'strain_rate_per_second': getattr(overclocked_limb.overclock, 'strain_rate_per_second', 0.0),
                    'alchemists_required': overclocked_limb.overclock.alchemists_required
                })
        
        maintenance_status['overclocks'] = overclocks_list
        maintenance_status['total'] = maintenance_status.get('total_overclocks', 0)
        maintenance_status['fading'] = maintenance_status.get('faded', 0)
        
        # Get worker specializations
        alchemist_ids = [d.id for d in alive_drones if d.current_job == 'alchemist']
        alchemist_specializations = {}
        for alchemist_id in alchemist_ids:
            specialization = game_state.alchemist_manager.alchemist_specializations.get(alchemist_id)
            if specialization:
                drone = game_state._get_drone_by_id(alchemist_id)
                if drone:
                    alchemist_specializations[alchemist_id] = {
                        'name': drone.name,
                        'specialization': specialization
                    }
        
        return jsonify({
            'success': True,
            'alchemist_count': alchemist_count,
            'alchemist_efficiency': alchemist_efficiency,
            'cycle_efficiency': cycle_efficiency,
            'system_efficiency': system_efficiency,
            'maintenance_status': maintenance_status,
            'specializations': alchemist_specializations
        })

@app.route('/api/game/actions/assign-jobs', methods=['POST'])
def assign_jobs():
    """Assign drones to jobs"""
    with game_lock:
        try:
            data = request.get_json()
            if not data:
                return jsonify({'success': False, 'error': 'No data provided'}), 400
            
            # Get current alive drones
            alive_drones = [d for d in game_state.drones if d.is_alive]
            
            # Clear all job assignments first
            for drone in alive_drones:
                drone.current_job = None
            
            # Assign jobs based on request
            assignments = {
                'gatherer_cycles': data.get('gatherer_cycles', 0),
                'gatherer_bitcoins': data.get('gatherer_bitcoins', 0),
                'gatherer_silicon': data.get('gatherer_silicon', 0),
                'defenders': data.get('defenders', 0),
                'researchers': data.get('researchers', 0),
                'weavers': data.get('weavers', 0),
                'alchemists': data.get('alchemists', 0)
            }
            
            job_names = {
                'gatherer_cycles': 'gatherer_cycles',
                'gatherer_bitcoins': 'gatherer_bitcoins',
                'gatherer_silicon': 'gatherer_silicon',
                'defenders': 'defending',
                'researchers': 'research',
                'weavers': 'weaver',
                'alchemists': 'alchemist'
            }
            
            drone_index = 0
            for job_key, count in assignments.items():
                job_name = job_names[job_key]
                for _ in range(int(count)):
                    if drone_index < len(alive_drones):
                        alive_drones[drone_index].current_job = job_name
                        drone_index += 1
            
            return jsonify({
                'success': True,
                'message': f'Assigned {drone_index} drones to jobs',
                'assignments': assignments
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/')
def index():
    """Serve main HTML page"""
    return send_from_directory('web/static', 'index.html')

if __name__ == '__main__':
    # Port forwarding configuration
    INTERNAL_PORT = 8080  # Internal port (router forwards external 80870 -> internal 8080)
    EXTERNAL_PORT = 80870  # External port (for reference)
    INTERNAL_IP = '192.168.1.21'  # Internal IP address (static/reserved in router)
    MAC_ADDRESS = 'd85ed384052c'  # MAC address for IP reservation
    
    print("=" * 60)
    print("SIMULACRA RANCHER - Web Server")
    print("=" * 60)
    print(f"Starting Flask server on port {INTERNAL_PORT}")
    print(f"Internal IP: {INTERNAL_IP} (static/reserved)")
    print(f"MAC Address: {MAC_ADDRESS}")
    print(f"External Port: {EXTERNAL_PORT} (forwarded to internal {INTERNAL_PORT})")
    print("")
    print("Access URLs:")
    print(f"  Local:    http://localhost:{INTERNAL_PORT}")
    print(f"  Internal: http://{INTERNAL_IP}:{INTERNAL_PORT}")
    print(f"  External: http://YOUR_PUBLIC_IP:{EXTERNAL_PORT}")
    print("")
    print("API endpoints:")
    print("  GET  /api/game/state - Get game state")
    print("  POST /api/game/actions/hatch - Open loot box")
    print("  POST /api/game/actions/save - Save game")
    print("  GET  /api/game/buildings - Get building info")
    print("  POST /api/game/buildings/<type> - Purchase building")
    print("  GET  /api/game/drones - Get all drones")
    print("  GET  /api/game/events - Get event log")
    print("  GET  /api/game/research - Get research tech tree")
    print("  POST /api/game/research/start - Start research")
    print("  POST /api/game/research/pause - Pause research")
    print("  POST /api/game/research/resume - Resume research")
    print("  POST /api/game/research/cancel - Cancel research")
    print("  GET  /api/game/training - Get training sessions")
    print("  POST /api/game/training/start - Start training")
    print("  POST /api/game/training/cancel - Cancel training")
    print("  GET  /api/game/graveyard - Get graveyard stats")
    print("  GET  /api/game/combat - Get combat status")
    print("  POST /api/game/combat/pause - Pause combat")
    print("  POST /api/game/combat/resume - Resume combat")
    print("  POST /api/game/actions/assign-jobs - Assign jobs")
    print("  POST /api/game/actions/auto-assign - Auto-assign drones to optimal jobs")
    print("  GET  /api/game/hardware - Get active hardware assemblies")
    print("  POST /api/game/hardware/calculate - Calculate hardware assembly cost")
    print("  POST /api/game/hardware/assemble - Start hardware assembly")
    print("  GET  /api/game/settings - Get game settings")
    print("  POST /api/game/settings/raids - Toggle raids")
    print("  POST /api/game/drones/<id>/sell - Sell drone")
    print("  GET  /api/game/uniques - Get Unique drones and slots")
    print("  POST /api/game/uniques/slot/place - Place Unique in slot")
    print("  POST /api/game/uniques/slot/remove - Remove Unique from slot")
    print("  GET  /api/game/uniques/pending-death - Check pending Unique death")
    print("  POST /api/game/uniques/death/choice - Handle Unique death choice")
    print("  POST /api/game/drones/<id>/rename - Rename drone")
    print("  GET  /api/game/crafting - Get crafting queue and recipes")
    print("  POST /api/game/crafting/start - Start crafting")
    print("  GET  /api/game/capture - Get capture status and limb inventory")
    print("  POST /api/game/capture/assemble - Assemble captured drone")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=INTERNAL_PORT)

