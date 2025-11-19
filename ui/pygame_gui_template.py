"""
Pygame GUI Template - Using pygame-gui library
Polished Overview menu with event log - ALL BUILDINGS & FEATURES
"""

import pygame
import pygame_gui
import sys
import io
from pathlib import Path
from typing import Optional, List, Dict
from collections import deque

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.buildings import BuildingType, BUILDING_BASE_COSTS, BUILDING_MAINTENANCE


# Constants
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 60

# Layout: 70% game, 30% log
GAME_PANEL_WIDTH = int(WINDOW_WIDTH * 0.70)
LOG_PANEL_WIDTH = WINDOW_WIDTH - GAME_PANEL_WIDTH

# Colors (dark theme with colored text)
COLORS = {
    'bg': (0, 0, 0),              # Solid black background
    'panel': (20, 20, 20),        # Dark panel
    'border': (40, 40, 40),       # Border
    'text': (220, 220, 220),      # Main text (light gray)
    'text_dim': (150, 150, 150),  # Dimmed text
    'accent': (100, 150, 255),    # Accent blue
    'warning': (255, 180, 100),   # Warning orange
    'danger': (255, 100, 100),    # Danger red
    'success': (100, 255, 150),   # Success green
    'cycles': (255, 215, 0),      # Cycles (gold)
    'bitcoins': (255, 140, 0),    # Bitcoins (orange)
    'silicon': (150, 200, 255),   # Silicon (light blue)
    'good_event': (100, 255, 100),    # Good events (green)
    'bad_event': (255, 100, 100),     # Bad events (red)
    'neutral_event': (200, 200, 200), # Neutral events (gray)
    'tier_basic': (150, 200, 255),    # Basic tier (blue)
    'tier_advanced': (200, 150, 255), # Advanced tier (purple)
    'tier_expert': (255, 200, 100),   # Expert tier (gold)
}

# Building descriptions and bonuses
BUILDING_INFO = {
    BuildingType.FARM: {
        'name': 'Farm',
        'bonus': '+0.05% cycle harvesting efficiency per farm',
        'tier': 'BASIC'
    },
    BuildingType.MINE: {
        'name': 'Mine',
        'bonus': '+0.05% bitcoin mining efficiency per mine',
        'tier': 'BASIC'
    },
    BuildingType.SAWMILL: {
        'name': 'Sawmill',
        'bonus': '+0.05% silicon gathering efficiency per sawmill',
        'tier': 'BASIC'
    },
    BuildingType.WAREHOUSE: {
        'name': 'Warehouse',
        'bonus': '+10% to base storage multiplier per warehouse',
        'tier': 'ADVANCED'
    },
    BuildingType.SMELTER: {
        'name': 'Smelter',
        'bonus': '+0.001% to smith-crafted item stats per smelter',
        'tier': 'ADVANCED'
    },
    BuildingType.LAB: {
        'name': 'Lab',
        'bonus': '+0.001% base stats per lab, -0.03% research cost per lab',
        'tier': 'ADVANCED'
    },
    BuildingType.TRAINING_GROUND: {
        'name': 'Training Ground',
        'bonus': '-injury risk, +1hr training soft cap per ground',
        'tier': 'EXPERT'
    },
    BuildingType.HOSPITAL: {
        'name': 'Hospital',
        'bonus': '+1% healing rate per hospital, enables limb regrowth',
        'tier': 'EXPERT'
    },
    BuildingType.ROAD: {
        'name': 'Road',
        'bonus': '-0.01% raid size per road, costs 0.10 cycles/min maintenance',
        'tier': 'EXPERT'
    },
}


class EventLogCapture:
    """Captures print statements for event log"""
    def __init__(self, max_lines: int = 100):
        self.log_lines: deque = deque(maxlen=max_lines)
        self.old_stdout = sys.stdout
    
    def write(self, text: str):
        """Capture print output"""
        if text.strip():
            # Filter out non-game messages
            if any(keyword in text for keyword in [
                '[PULSE]', '[TRAINING]', '[COMBAT]', '[RAID]', '[GRAVEYARD]',
                '[CONSUMPTION]', '[STARVATION]', '[WARNING]', '[RESEARCH]',
                '[BREEDING]', '[SYSTEM FAILURE]', '[+]', '[-]', '[~]',
                '[GAME OVER]', '[DEFEAT]', '[VICTORY]'
            ]):
                self.log_lines.append(text.strip())
        # Also write to original stdout (for console)
        self.old_stdout.write(text)
    
    def flush(self):
        self.old_stdout.flush()
    
    def get_log_html(self) -> str:
        """Get log as HTML with colors"""
        html_lines = []
        for line in self.log_lines:
            # Color code by event type
            if '[+]' in line or 'GOOD EVENT' in line:
                color = COLORS['good_event']
            elif '[-]' in line or 'BAD EVENT' in line or 'SYSTEM FAILURE' in line:
                color = COLORS['bad_event']
            elif '[~]' in line or 'NEUTRAL' in line:
                color = COLORS['neutral_event']
            elif '[RAID]' in line or '[COMBAT]' in line:
                color = COLORS['danger']
            elif '[TRAINING]' in line and 'gained' in line:
                color = COLORS['success']
            elif '[PULSE]' in line:
                color = COLORS['accent']
            else:
                color = COLORS['text']
            
            # Convert RGB to hex
            hex_color = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
            html_lines.append(f'<font color="{hex_color}">{line}</font>')
        
        return '<br>'.join(html_lines) if html_lines else '<font color="#999999">No events yet...</font>'


class PygameGUITemplate:
    """Template-based UI using pygame-gui library"""
    
    def __init__(self, game: GameState):
        pygame.init()
        
        self.game = game
        
        # Create window
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Simulacra Rancher")
        
        # Create UI manager (we'll use HTML colors in labels instead)
        self.ui_manager = pygame_gui.UIManager((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Current view
        self.current_view = "overview"
        
        # Event log capture
        self.event_log = EventLogCapture(max_lines=200)
        sys.stdout = self.event_log
        
        # Building UI elements storage
        self.building_buttons: Dict[BuildingType, pygame_gui.elements.UIButton] = {}
        self.building_cost_labels: Dict[BuildingType, pygame_gui.elements.UITextBox] = {}
        self.building_count_labels: Dict[BuildingType, pygame_gui.elements.UITextBox] = {}
        
        # Create UI elements
        self._create_ui()
        
        print("[UI] Template-based UI initialized")
    
    def _create_ui(self):
        """Create all UI elements from template"""
        
        # Top bar panel (full width)
        self.top_panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, 0, WINDOW_WIDTH, 60),
            manager=self.ui_manager
        )
        
        # Resource labels in top bar (colored, using UITextBox for HTML support)
        self.cycles_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(20, 10, 250, 40),
            html_text="<font color='#FFD700'>Cycles: 0/0</font>",
            manager=self.ui_manager,
            container=self.top_panel
        )
        
        self.bitcoins_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(280, 10, 200, 40),
            html_text="<font color='#FF8C00'>Bitcoins: 0</font>",
            manager=self.ui_manager,
            container=self.top_panel
        )
        
        self.silicon_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(490, 10, 200, 40),
            html_text="<font color='#96C8FF'>Silicon: 0</font>",
            manager=self.ui_manager,
            container=self.top_panel
        )
        
        self.drones_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(700, 10, 200, 40),
            html_text="<font color='#64FF96'>Drones: 0/0</font>",
            manager=self.ui_manager,
            container=self.top_panel
        )
        
        # Navigation buttons (bottom bar)
        self.nav_panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(0, WINDOW_HEIGHT - 50, WINDOW_WIDTH, 50),
            manager=self.ui_manager
        )
        
        self.overview_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(20, 10, 100, 30),
            text="Overview",
            manager=self.ui_manager,
            container=self.nav_panel,
            tool_tip_text="Main game overview and stats"
        )
        
        self.drones_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(130, 10, 100, 30),
            text="Drones",
            manager=self.ui_manager,
            container=self.nav_panel,
            tool_tip_text="View and manage all drones"
        )
        
        self.buildings_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(240, 10, 100, 30),
            text="Buildings",
            manager=self.ui_manager,
            container=self.nav_panel,
            tool_tip_text="View and purchase buildings"
        )
        
        self.research_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(350, 10, 100, 30),
            text="Research",
            manager=self.ui_manager,
            container=self.nav_panel,
            tool_tip_text="Research technologies"
        )
        
        # Main game panel (70% width, LEFT side) - for all buttons organized by category (scrollable)
        self.game_panel = pygame_gui.elements.UIScrollingContainer(
            relative_rect=pygame.Rect(0, 60, GAME_PANEL_WIDTH, WINDOW_HEIGHT - 110),
            manager=self.ui_manager
        )
        
        # Event log panel (30% width, RIGHT side) - scrolling event log
        self.log_panel = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect(GAME_PANEL_WIDTH, 60, LOG_PANEL_WIDTH, WINDOW_HEIGHT - 110),
            manager=self.ui_manager
        )
        
        # Event log title
        log_title = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect(10, 5, LOG_PANEL_WIDTH - 20, 25),
            text="<b>Event Log</b>",
            manager=self.ui_manager,
            container=self.log_panel
        )
        
        # Event log text box (scrollable)
        self.event_log_text = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(10, 30, LOG_PANEL_WIDTH - 20, WINDOW_HEIGHT - 140),
            html_text="<font color='#999999'>No events yet...</font>",
            manager=self.ui_manager,
            container=self.log_panel
        )
        
        # LEFT SIDE: All buttons organized by category - MOBILE FIRST (vertical stacking, scrollable)
        # Make the game panel scrollable
        button_width = GAME_PANEL_WIDTH - 40  # Full width minus margins
        button_height = 40  # Standard button height
        y_start = 20
        y_spacing = 75  # Space for button + cost + count
        
        # CATEGORY: Actions
        self.hatch_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(20, y_start, button_width, button_height),
            text="Hatch Loot Box",
            manager=self.ui_manager,
            container=self.game_panel,
            tool_tip_text="Open a loot box (Cost: 100 cycles, 1 box required)"
        )
        self.hatch_cost_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(20, y_start + 43, button_width, 25),
            html_text="<font color='#999999'><b>Cost: 100 cycles</b></font>",
            manager=self.ui_manager,
            container=self.game_panel
        )
        y_start += y_spacing
        
        self.save_btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(20, y_start, button_width, button_height),
            text="Save Game",
            manager=self.ui_manager,
            container=self.game_panel,
            tool_tip_text="Save your current game progress"
        )
        y_start += y_spacing
        
        # CATEGORY: Basic Buildings (vertical stack)
        self._create_building_ui(BuildingType.FARM, 20, y_start, 0, self.game_panel, button_width, button_height)
        y_start += y_spacing
        self._create_building_ui(BuildingType.MINE, 20, y_start, 0, self.game_panel, button_width, button_height)
        y_start += y_spacing
        self._create_building_ui(BuildingType.SAWMILL, 20, y_start, 0, self.game_panel, button_width, button_height)
        y_start += y_spacing
        
        # CATEGORY: Advanced Buildings (vertical stack)
        self._create_building_ui(BuildingType.WAREHOUSE, 20, y_start, 1, self.game_panel, button_width, button_height)
        y_start += y_spacing
        self._create_building_ui(BuildingType.SMELTER, 20, y_start, 1, self.game_panel, button_width, button_height)
        y_start += y_spacing
        self._create_building_ui(BuildingType.LAB, 20, y_start, 1, self.game_panel, button_width, button_height)
        y_start += y_spacing
        
        # CATEGORY: Expert Buildings (vertical stack)
        self._create_building_ui(BuildingType.TRAINING_GROUND, 20, y_start, 2, self.game_panel, button_width, button_height)
        y_start += y_spacing
        self._create_building_ui(BuildingType.HOSPITAL, 20, y_start, 2, self.game_panel, button_width, button_height)
        y_start += y_spacing
        self._create_building_ui(BuildingType.ROAD, 20, y_start, 2, self.game_panel, button_width, button_height)
        
        # Stats text area (scrollable, colored) - below all buttons
        self.stats_text = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(20, y_start + y_spacing, GAME_PANEL_WIDTH - 40, 300),
            html_text="<b>Game Stats</b><br>Loading...",
            manager=self.ui_manager,
            container=self.game_panel
        )
        
        # Set scrollable container content height (tall enough for all content)
        self.game_panel.set_scrollable_area_dimensions((GAME_PANEL_WIDTH, y_start + y_spacing + 350))
        
        # Drones list (for drones view - hidden initially)
        self.drones_list = pygame_gui.elements.UISelectionList(
            relative_rect=pygame.Rect(20, 20, GAME_PANEL_WIDTH - 40, WINDOW_HEIGHT - 200),
            item_list=[],
            manager=self.ui_manager,
            container=self.game_panel
        )
        self.drones_list.hide()
        
        # Status label (colored, using UITextBox for HTML)
        self.status_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(20, WINDOW_HEIGHT - 180, GAME_PANEL_WIDTH - 40, 30),
            html_text="<font color='#64FF96'>Ready</font>",
            manager=self.ui_manager,
            container=self.game_panel
        )
    
    def _create_building_ui(self, building_type: BuildingType, x: int, y: int, tier: int, container, button_width: int, button_height: int = 40):
        """Create UI for a single building type - MOBILE FIRST (touch-friendly)"""
        info = BUILDING_INFO[building_type]
        tier_colors = {
            0: COLORS['tier_basic'],
            1: COLORS['tier_advanced'],
            2: COLORS['tier_expert']
        }
        tier_color = tier_colors[tier]
        tier_hex = f"#{tier_color[0]:02x}{tier_color[1]:02x}{tier_color[2]:02x}"
        
        # Get initial cost for tooltip
        initial_cost = self.game.building_manager.calculate_cost(building_type)
        tooltip = self._get_building_tooltip(building_type)
        
        # Button with tooltip (larger for mobile touch)
        btn = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(x, y, button_width, button_height),
            text=info['name'],
            manager=self.ui_manager,
            container=container,
            tool_tip_text=tooltip
        )
        self.building_buttons[building_type] = btn
        
        # Cost label (readable for mobile)
        cost_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(x, y + button_height + 3, button_width, 25),
            html_text="<font color='#999999'><b>Cost: 0</b></font>",
            manager=self.ui_manager,
            container=container
        )
        self.building_cost_labels[building_type] = cost_label
        
        # Count label (shows how many you have)
        count_label = pygame_gui.elements.UITextBox(
            relative_rect=pygame.Rect(x, y + button_height + 28, button_width, 20),
            html_text=f"<font color='{tier_hex}'>Owned: 0</font>",
            manager=self.ui_manager,
            container=container
        )
        self.building_count_labels[building_type] = count_label
    
    def _get_building_tooltip(self, building_type: BuildingType) -> str:
        """Generate tooltip text with cost and bonus"""
        info = BUILDING_INFO[building_type]
        cost = self.game.building_manager.calculate_cost(building_type)
        count = self.game.building_manager.get_building_count(building_type)
        maintenance = BUILDING_MAINTENANCE.get(building_type, 0)
        
        tooltip = f"{info['name']} ({info['tier']} Tier)\n"
        tooltip += f"Bonus: {info['bonus']}\n"
        tooltip += f"Current: {count} owned\n"
        tooltip += f"Next cost: {cost:.0f} cycles"
        
        if maintenance > 0:
            tooltip += f"\nMaintenance: {maintenance} cycles/min"
        
        return tooltip
    
    def _update_building_tooltips(self):
        """Update all building button tooltips with current costs"""
        for building_type, button in self.building_buttons.items():
            tooltip = self._get_building_tooltip(building_type)
            # Note: pygame-gui doesn't support updating tooltips dynamically
            # We'll show cost in the label instead
    
    def _update_stats_display(self):
        """Update stats display with current game state (colored)"""
        stats = self.game.get_game_stats()
        
        # Update top bar (colored HTML)
        cycles_color = COLORS['cycles']
        cycles_hex = f"#{cycles_color[0]:02x}{cycles_color[1]:02x}{cycles_color[2]:02x}"
        self.cycles_label.html_text = f"<font color='{cycles_hex}'>Cycles: {stats['cycles']:.1f}/{stats['cycle_cap']:.1f}</font>"
        self.cycles_label.rebuild()
        
        bitcoins_color = COLORS['bitcoins']
        bitcoins_hex = f"#{bitcoins_color[0]:02x}{bitcoins_color[1]:02x}{bitcoins_color[2]:02x}"
        self.bitcoins_label.html_text = f"<font color='{bitcoins_hex}'>Bitcoins: {stats['bitcoins']:.1f}</font>"
        self.bitcoins_label.rebuild()
        
        silicon_color = COLORS['silicon']
        silicon_hex = f"#{silicon_color[0]:02x}{silicon_color[1]:02x}{silicon_color[2]:02x}"
        self.silicon_label.html_text = f"<font color='{silicon_hex}'>Silicon: {stats['silicon']:.1f}</font>"
        self.silicon_label.rebuild()
        
        drones_color = COLORS['success'] if stats['alive_drones'] > 0 else COLORS['danger']
        drones_hex = f"#{drones_color[0]:02x}{drones_color[1]:02x}{drones_color[2]:02x}"
        self.drones_label.html_text = f"<font color='{drones_hex}'>Drones: {stats['alive_drones']}/{stats['total_drones']}</font>"
        self.drones_label.rebuild()
        
        # Update hatch button cost
        cycles = stats['cycles']
        hatch_cost = 100
        hatch_color = COLORS['success'] if cycles >= hatch_cost and self.game.loot_box_pool > 0 else COLORS['danger']
        hatch_hex = f"#{hatch_color[0]:02x}{hatch_color[1]:02x}{hatch_color[2]:02x}"
        self.hatch_cost_label.html_text = f"<font color='{hatch_hex}'><b>Cost: 100 cycles</b></font>"
        self.hatch_cost_label.rebuild()
        
        # Update building costs and counts
        for building_type in BuildingType:
            cost = self.game.building_manager.calculate_cost(building_type)
            count = self.game.building_manager.get_building_count(building_type)
            info = BUILDING_INFO[building_type]
            
            # Color cost based on affordability
            cost_color = COLORS['success'] if cycles >= cost else COLORS['danger']
            cost_hex = f"#{cost_color[0]:02x}{cost_color[1]:02x}{cost_color[2]:02x}"
            
            # Update cost label (bold, large, readable)
            cost_text = f"<font color='{cost_hex}'><b>Cost: {cost:.0f}</b></font>"
            self.building_cost_labels[building_type].html_text = cost_text
            self.building_cost_labels[building_type].rebuild()
            
            # Update count label
            tier = 0 if building_type in [BuildingType.FARM, BuildingType.MINE, BuildingType.SAWMILL] else \
                  1 if building_type in [BuildingType.WAREHOUSE, BuildingType.SMELTER, BuildingType.LAB] else 2
            tier_colors = {
                0: COLORS['tier_basic'],
                1: COLORS['tier_advanced'],
                2: COLORS['tier_expert']
            }
            tier_color = tier_colors[tier]
            tier_hex = f"#{tier_color[0]:02x}{tier_color[1]:02x}{tier_color[2]:02x}"
            count_text = f"<font color='{tier_hex}'>Owned: {count}</font>"
            self.building_count_labels[building_type].html_text = count_text
            self.building_count_labels[building_type].rebuild()
            
            # Note: Tooltips are set at creation, but cost is visible in label below button
        
        # Update stats text box (colored HTML)
        cycles_hex = f"#{COLORS['cycles'][0]:02x}{COLORS['cycles'][1]:02x}{COLORS['cycles'][2]:02x}"
        bitcoins_hex = f"#{COLORS['bitcoins'][0]:02x}{COLORS['bitcoins'][1]:02x}{COLORS['bitcoins'][2]:02x}"
        silicon_hex = f"#{COLORS['silicon'][0]:02x}{COLORS['silicon'][1]:02x}{COLORS['silicon'][2]:02x}"
        success_hex = f"#{COLORS['success'][0]:02x}{COLORS['success'][1]:02x}{COLORS['success'][2]:02x}"
        danger_hex = f"#{COLORS['danger'][0]:02x}{COLORS['danger'][1]:02x}{COLORS['danger'][2]:02x}"
        
        html_text = f"""
        <b><font color='#6496FF'>Resources:</font></b><br>
        <font color='{cycles_hex}'>Cycles: {stats['cycles']:.1f}/{stats['cycle_cap']:.1f}</font><br>
        <font color='{bitcoins_hex}'>Bitcoins: {stats['bitcoins']:.1f}</font><br>
        <font color='{silicon_hex}'>Silicon: {stats['silicon']:.1f}</font><br><br>
        
        <b><font color='#6496FF'>Drones:</font></b><br>
        Total: {stats['total_drones']}<br>
        <font color='{success_hex}'>Alive: {stats['alive_drones']}</font><br>
        <font color='{danger_hex}'>Dead: {stats['dead_drones']}</font><br><br>
        
        <b><font color='#6496FF'>Jobs:</font></b><br>
        Gatherers: {stats.get('gatherer_cycles', 0) + stats.get('gatherer_bitcoins', 0) + stats.get('gatherer_silicon', 0)}<br>
        Defenders: {stats.get('defenders', 0)}<br>
        Merchants: {stats.get('merchants', 0)}<br><br>
        
        <b><font color='#6496FF'>Buildings:</font></b><br>
        Total: {stats.get('total_buildings', 0)}<br><br>
        
        <b><font color='#6496FF'>Research:</font></b><br>
        Completed: {stats.get('research_completed', 0)}/{stats.get('research_total', 0)}<br>
        Active: <font color='{success_hex if stats.get('research_active') else '#999999'}'>{'Yes' if stats.get('research_active') else 'No'}</font><br><br>
        
        <b><font color='#6496FF'>Loot Boxes:</font></b><br>
        Available: {self.game.loot_box_pool}<br>
        <font color='{cycles_hex}'>Cost: 100 cycles</font>
        """
        self.stats_text.html_text = html_text
        self.stats_text.rebuild()
    
    def _update_event_log(self):
        """Update event log display"""
        log_html = self.event_log.get_log_html()
        self.event_log_text.html_text = log_html
        self.event_log_text.rebuild()
    
    def _update_drones_list(self):
        """Update drones list for drones view"""
        alive_drones = [d for d in self.game.drones if d.is_alive]
        drone_items = []
        
        for drone in alive_drones:
            name = drone.get_display_name() if hasattr(drone, 'get_display_name') else drone.name
            job = drone.current_job or "merchant"
            hp = f"{drone.hp:.0f}/{drone.max_hp:.0f}"
            rarity = drone.rarity.value.upper() if drone.rarity else "WILD"
            item_text = f"{name} | {job} | HP: {hp} | {rarity}"
            drone_items.append(item_text)
        
        self.drones_list.set_item_list(drone_items)
    
    def _switch_view(self, view: str):
        """Switch between different views"""
        self.current_view = view
        
        # Hide all view-specific elements
        self.stats_text.hide()
        self.drones_list.hide()
        
        # Building buttons are always visible (on right side)
        # No need to hide/show them
        
        # Show appropriate elements
        if view == "overview":
            self.stats_text.show()
            self.hatch_btn.show()
            self.save_btn.show()
        elif view == "drones":
            self.drones_list.show()
            self._update_drones_list()
            self.hatch_btn.hide()
            self.save_btn.hide()
    
    def _handle_ui_event(self, event):
        """Handle UI button clicks and events"""
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            # Suppress print output during UI actions (but capture for log)
            old_stdout = sys.stdout
            sys.stdout = self.event_log
            try:
                if event.ui_element == self.overview_btn:
                    self._switch_view("overview")
                elif event.ui_element == self.drones_btn:
                    self._switch_view("drones")
                elif event.ui_element == self.buildings_btn:
                    self._switch_view("overview")  # Buildings shown in overview
                elif event.ui_element == self.research_btn:
                    self._switch_view("research")
                elif event.ui_element == self.hatch_btn:
                    result = self.game.open_loot_box()
                    if result:
                        drone = result.get('drone')
                        if drone:
                            rarity = drone.rarity.value.upper() if drone.rarity else "NORMAL"
                            self.status_label.html_text = f"<font color='#64FF96'>Opened loot box: {drone.name} ({rarity})</font>"
                            self.status_label.rebuild()
                    else:
                        self.status_label.html_text = "<font color='#FF6464'>Cannot afford loot box (need 100 cycles and 1 box)</font>"
                        self.status_label.rebuild()
                elif event.ui_element == self.save_btn:
                    self.game.save_game()
                    self.status_label.html_text = "<font color='#64FF96'>Game saved!</font>"
                    self.status_label.rebuild()
                elif event.ui_element in self.building_buttons.values():
                    # Find which building was clicked
                    for building_type, button in self.building_buttons.items():
                        if event.ui_element == button:
                            success = self.game.purchase_building(building_type)
                            info = BUILDING_INFO[building_type]
                            if success:
                                self.status_label.html_text = f"<font color='#64FF96'>{info['name']} purchased!</font>"
                            else:
                                cost = self.game.building_manager.calculate_cost(building_type)
                                self.status_label.html_text = f"<font color='#FF6464'>Failed to buy {info['name']} (need {cost:.0f} cycles)</font>"
                            self.status_label.rebuild()
                            break
            finally:
                sys.stdout = old_stdout
    
    def run(self):
        """Main UI loop"""
        print("[UI] Starting template-based UI...")
        
        time_delta = 0
        log_update_counter = 0
        
        while self.running:
            time_delta = self.clock.tick(FPS) / 1000.0
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Pass events to UI manager
                self.ui_manager.process_events(event)
                
                # Handle UI-specific events
                self._handle_ui_event(event)
            
            # Update game (capture output for log)
            old_stdout = sys.stdout
            sys.stdout = self.event_log
            try:
                self.game.update(time_delta)
            finally:
                sys.stdout = old_stdout
            
            # Update UI
            self.ui_manager.update(time_delta)
            self._update_stats_display()
            
            # Update event log every 10 frames (to avoid lag)
            log_update_counter += 1
            if log_update_counter >= 10:
                self._update_event_log()
                log_update_counter = 0
            
            # Render (solid black background)
            self.screen.fill(COLORS['bg'])
            self.ui_manager.draw_ui(self.screen)
            pygame.display.update()
        
        # Restore stdout
        sys.stdout = self.event_log.old_stdout
        pygame.quit()
