"""
Pygame UI for Simulacra Rancher
Main UI controller and rendering system
"""

import pygame
import sys
from typing import Optional, Dict, List
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState


# Constants - Base resolution (all UI elements scale from this)
BASE_WIDTH = 1280
BASE_HEIGHT = 720
FPS = 60

# Current window size (can be different, but UI scales from base)
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

# Colors (dark theme - digital wasteland aesthetic)
COLORS = {
    'bg': (20, 20, 25),           # Dark background
    'panel': (30, 30, 40),        # Panel background
    'border': (60, 60, 80),       # Border color
    'text': (220, 220, 220),      # Main text
    'text_dim': (150, 150, 150),  # Dimmed text
    'accent': (100, 150, 255),    # Accent blue
    'warning': (255, 150, 100),   # Warning orange
    'danger': (255, 100, 100),    # Danger red
    'success': (100, 255, 150),   # Success green
    'cycles': (255, 200, 50),     # Cycles (gold)
    'bitcoins': (255, 165, 0),    # Bitcoins (orange)
    'silicon': (200, 200, 255),   # Silicon (light blue)
}


class PygameUI:
    """Main Pygame UI controller"""
    
    def __init__(self, game: GameState, window_width: int = WINDOW_WIDTH, window_height: int = WINDOW_HEIGHT):
        # Initialize pygame
        pygame.init()
        
        # Check if display is available
        if not pygame.display.get_init():
            raise RuntimeError("Pygame display initialization failed!")
        
        self.game = game
        
        # Window size (can be different from base, but UI scales)
        self.window_width = window_width
        self.window_height = window_height
        
        # Calculate scale factors
        self.scale_x = self.window_width / BASE_WIDTH
        self.scale_y = self.window_height / BASE_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)  # Uniform scaling to maintain aspect ratio
        
        # Create display surface
        self.screen = pygame.display.set_mode((self.window_width, self.window_height))
        pygame.display.set_caption("Simulacra Rancher")
        
        # Verify screen was created
        if self.screen is None:
            raise RuntimeError("Failed to create pygame display surface!")
        
        # Bring window to front (Windows-specific)
        try:
            import os
            if os.name == 'nt':  # Windows
                import ctypes
                hwnd = pygame.display.get_wm_info()['window']
                ctypes.windll.user32.SetForegroundWindow(hwnd)
                ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        except:
            pass  # Non-critical, continue anyway
        
        print(f"[UI] Window created: {self.window_width}x{self.window_height} (scale: {self.scale:.2f})")
        print(f"[UI] Screen surface: {self.screen.get_size()}")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Fonts (scaled from base sizes)
        base_font_small = 16
        base_font_medium = 20
        base_font_large = 28
        base_font_title = 36
        
        try:
            default_font = pygame.font.get_default_font()
            self.font_small = pygame.font.Font(default_font, int(base_font_small * self.scale))
            self.font_medium = pygame.font.Font(default_font, int(base_font_medium * self.scale))
            self.font_large = pygame.font.Font(default_font, int(base_font_large * self.scale))
            self.font_title = pygame.font.Font(default_font, int(base_font_title * self.scale))
        except:
            # Fallback
            self.font_small = pygame.font.Font(None, int(base_font_small * self.scale))
            self.font_medium = pygame.font.Font(None, int(base_font_medium * self.scale))
            self.font_large = pygame.font.Font(None, int(base_font_large * self.scale))
            self.font_title = pygame.font.Font(None, int(base_font_title * self.scale))
        
        # UI State
        self.selected_drone_idx: Optional[int] = None
        self.view_mode: str = "overview"  # overview, drones, buildings, research, etc.
        
        # Interactive elements
        self.buttons: List[Dict] = []  # List of button dicts: {rect, text, action, color}
        self.input_mode: bool = False
        self.input_text: str = ""
        self.input_callback: Optional[callable] = None
        
        # Delta time accumulator (for 60 FPS game loop)
        self.delta_time = 1.0 / FPS
    
    def scale_value(self, value: float) -> int:
        """Scale a value from base resolution to current resolution"""
        return int(value * self.scale)
    
    def scale_rect(self, x: float, y: float, w: float, h: float) -> pygame.Rect:
        """Create a scaled rect from base coordinates"""
        return pygame.Rect(
            int(x * self.scale_x),
            int(y * self.scale_y),
            int(w * self.scale_x),
            int(h * self.scale_y)
        )
    
    def run(self):
        """Main UI loop"""
        print("[UI] Starting main loop...")
        print("[UI] Window should be visible now. Press ESC to quit.")
        print("[UI] If you don't see the window, check your taskbar or Alt+Tab to find it.")
        
        frame_count = 0
        try:
            while self.running:
                # Handle events
                self._handle_events()
                
                # Update game (60 FPS)
                # Suppress print output during UI (game still runs, just quieter)
                import io
                import sys
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()
                try:
                    self.game.update(self.delta_time)
                finally:
                    sys.stdout = old_stdout
                
                # Render
                self._render()
                
                # Update display
                pygame.display.flip()
                self.clock.tick(FPS)
                
                # Debug: Print every 60 frames (once per second)
                frame_count += 1
                if frame_count % 60 == 0:
                    print(f"[UI] Running... (frame {frame_count}, FPS: {self.clock.get_fps():.1f})")
                    
        except KeyboardInterrupt:
            print("\n[UI] Interrupted by user")
        except Exception as e:
            print(f"[UI] Error in main loop: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("[UI] Shutting down...")
            pygame.quit()
    
    def _handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if self.input_mode:
                    # Handle input mode
                    if event.key == pygame.K_RETURN:
                        # Submit input
                        if self.input_callback:
                            self.input_callback(self.input_text)
                        self.input_mode = False
                        self.input_text = ""
                        self.input_callback = None
                    elif event.key == pygame.K_ESCAPE:
                        # Cancel input
                        self.input_mode = False
                        self.input_text = ""
                        self.input_callback = None
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    else:
                        # Add character
                        if event.unicode.isprintable():
                            self.input_text += event.unicode
                else:
                    # Normal mode
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_1:
                        self.view_mode = "overview"
                    elif event.key == pygame.K_2:
                        self.view_mode = "drones"
                    elif event.key == pygame.K_3:
                        self.view_mode = "buildings"
                    elif event.key == pygame.K_4:
                        self.view_mode = "research"
                    elif event.key == pygame.K_s and pygame.key.get_pressed()[pygame.K_LCTRL]:
                        # Ctrl+S to save
                        self.game.save_game()
                        print("[SAVED] Game saved")
                    elif event.key == pygame.K_h:
                        # H to hatch/open loot box
                        self._open_loot_box()
                    elif event.key == pygame.K_b:
                        # B to buy building (opens input)
                        self._start_building_input()
                    elif event.unicode == '/':
                        # / to open command input
                        self._start_command_input()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self._handle_click(event.pos)
    
    def _handle_click(self, pos: tuple):
        """Handle mouse clicks"""
        x, y = pos
        
        # Check buttons
        for button in self.buttons:
            if button['rect'].collidepoint(x, y):
                if button.get('action'):
                    button['action']()
                return
        
        # Handle view-specific clicks
        if self.view_mode == "drones":
            self._handle_drone_click(x, y)
        elif self.view_mode == "overview":
            self._handle_overview_click(x, y)
    
    def _handle_drone_click(self, x: int, y: int):
        """Handle clicks in drones view"""
        # Calculate which drone was clicked (if any)
        start_y = self.scale_value(80 + 60)  # After title
        row_height = self.scale_value(28)
        
        if y < start_y:
            return
        
        drone_idx = (y - start_y) // row_height
        alive_drones = [d for d in self.game.drones if d.is_alive]
        
        # Check if clicking on name area (first 140 pixels)
        name_area_x = self.scale_value(20)
        name_area_width = self.scale_value(140)
        
        if 0 <= drone_idx < len(alive_drones) and name_area_x <= x <= name_area_x + name_area_width:
            self.selected_drone_idx = drone_idx
    
    def _handle_overview_click(self, x: int, y: int):
        """Handle clicks in overview view"""
        # TODO: Add clickable buttons for quick actions
        pass
    
    def _add_button(self, rect: pygame.Rect, text: str, action: callable, color: tuple = None):
        """Add a button to the UI"""
        if color is None:
            color = COLORS['accent']
        self.buttons.append({
            'rect': rect,
            'text': text,
            'action': action,
            'color': color
        })
    
    def _render_button(self, button: Dict):
        """Render a single button"""
        rect = button['rect']
        color = button['color']
        text = button['text']
        
        # Check if mouse is hovering
        mouse_pos = pygame.mouse.get_pos()
        is_hover = rect.collidepoint(mouse_pos)
        
        # Darken color on hover
        if is_hover:
            color = tuple(max(0, c - 30) for c in color)
        
        # Draw button background
        pygame.draw.rect(self.screen, color, rect)
        border_color = COLORS['accent'] if is_hover else COLORS['border']
        pygame.draw.rect(self.screen, border_color, rect, 2)
        
        # Draw text centered (wrap if too long)
        words = text.split()
        if len(words) > 2:
            # Split long text
            text = ' '.join(words[:2]) + '\n' + ' '.join(words[2:])
        
        # Handle multi-line text
        lines = text.split('\n')
        total_height = len(lines) * self.font_small.get_height()
        start_y = rect.centery - total_height // 2
        
        for line in lines:
            text_surf = self.font_small.render(line, True, COLORS['text'])
            text_rect = text_surf.get_rect(centerx=rect.centerx, y=start_y)
            self.screen.blit(text_surf, text_rect)
            start_y += self.font_small.get_height()
    
    def _render(self):
        """Render the entire UI"""
        # Clear screen
        self.screen.fill(COLORS['bg'])
        
        # Clear buttons list (will be repopulated each frame)
        self.buttons = []
        
        # Always render top bar (resources, time, etc.)
        self._render_top_bar()
        
        # Render based on view mode
        if self.view_mode == "overview":
            self._render_overview()
        elif self.view_mode == "drones":
            self._render_drones_view()
        elif self.view_mode == "buildings":
            self._render_buildings_view()
        elif self.view_mode == "research":
            self._render_research_view()
        
        # Render all buttons
        for button in self.buttons:
            self._render_button(button)
        
        # Render input box if in input mode
        if self.input_mode:
            self._render_input_box()
        
        # Render bottom status bar
        self._render_status_bar()
    
    def _render_top_bar(self):
        """Render top resource bar"""
        stats = self.game.get_game_stats()
        
        # Background panel (scaled)
        panel_height = self.scale_value(60)
        panel_rect = pygame.Rect(0, 0, self.window_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel'], panel_rect)
        pygame.draw.line(self.screen, COLORS['border'], (0, panel_height), (self.window_width, panel_height), self.scale_value(2))
        
        y = 10
        x = 20
        
        # Game time
        hours = stats['time_played'] / 3600.0
        self._render_text(f"Time: {hours:.2f}h", x, y, COLORS['text'], self.font_medium)
        x += 150
        
        # Pulse phase
        phase = stats.get('pulse_phase', 'warmup')
        self._render_text(f"Phase: {phase.upper()}", x, y, COLORS['accent'], self.font_medium)
        x += 150
        
        # Cycles
        self._render_text(f"Cycles: {stats['cycles']:.1f}/{stats['cycle_cap']:.1f}", x, y, COLORS['cycles'], self.font_medium)
        x += 200
        
        # Bitcoins
        self._render_text(f"Bitcoins: {stats['bitcoins']:.1f}", x, y, COLORS['bitcoins'], self.font_medium)
        x += 180
        
        # Silicon
        self._render_text(f"Silicon: {stats['silicon']:.1f}", x, y, COLORS['silicon'], self.font_medium)
        x += 180
        
        # Drones count
        drones_color = COLORS['success'] if stats['alive_drones'] > 0 else COLORS['danger']
        self._render_text(f"Drones: {stats['alive_drones']}/{stats['total_drones']}", x, y, drones_color, self.font_medium)
    
    def _render_status_bar(self):
        """Render bottom status/help bar with navigation buttons"""
        bar_height = self.scale_value(40)
        bar_rect = pygame.Rect(0, self.window_height - bar_height, self.window_width, bar_height)
        pygame.draw.rect(self.screen, COLORS['panel'], bar_rect)
        pygame.draw.line(self.screen, COLORS['border'], (0, self.window_height - bar_height), 
                        (self.window_width, self.window_height - bar_height), self.scale_value(2))
        
        # Navigation buttons
        nav_x = self.scale_value(20)
        nav_y = self.window_height - self.scale_value(35)
        nav_width = self.scale_value(90)
        nav_height = self.scale_value(25)
        nav_spacing = self.scale_value(5)
        
        views = [
            ("Overview", "overview"),
            ("Drones", "drones"),
            ("Buildings", "buildings"),
            ("Research", "research")
        ]
        
        for i, (label, view) in enumerate(views):
            btn_x = nav_x + i * (nav_width + nav_spacing)
            btn_rect = pygame.Rect(btn_x, nav_y, nav_width, nav_height)
            btn_color = COLORS['accent'] if self.view_mode == view else COLORS['text_dim']
            self._add_button(btn_rect, label, lambda v=view: setattr(self, 'view_mode', v), btn_color)
        
        # Help text (right side)
        help_x = nav_x + len(views) * (nav_width + nav_spacing) + self.scale_value(20)
        help_text = "Click buttons to interact | [ESC] Quit | [Ctrl+S] Save"
        text_surf = self.font_small.render(help_text, True, COLORS['text_dim'])
        self.screen.blit(text_surf, (help_x, nav_y + self.scale_value(3)))
    
    def _render_overview(self):
        """Render main overview screen"""
        y = 80
        x = 20
        
        # Title
        self._render_text("SIMULACRA RANCHER", x, y, COLORS['accent'], self.font_title)
        y += 60
        
        # Quick action buttons (two rows to prevent overlap)
        button_y = y
        button_x = x
        button_width = 110
        button_height = 35
        button_spacing = 10
        
        # Row 1: Main actions
        hatch_rect = self.scale_rect(button_x, button_y, button_width, button_height)
        self._add_button(hatch_rect, "Hatch", self._open_loot_box, COLORS['accent'])
        button_x += button_width + button_spacing
        
        save_rect = self.scale_rect(button_x, button_y, button_width, button_height)
        self._add_button(save_rect, "Save", lambda: self.game.save_game(), COLORS['text_dim'])
        button_x += button_width + button_spacing
        
        # Row 2: Buildings
        button_y += button_height + button_spacing
        button_x = x
        
        farm_rect = self.scale_rect(button_x, button_y, button_width, button_height)
        self._add_button(farm_rect, "Farm", lambda: self._purchase_building("farm"), COLORS['success'])
        button_x += button_width + button_spacing
        
        mine_rect = self.scale_rect(button_x, button_y, button_width, button_height)
        self._add_button(mine_rect, "Mine", lambda: self._purchase_building("mine"), COLORS['bitcoins'])
        button_x += button_width + button_spacing
        
        sawmill_rect = self.scale_rect(button_x, button_y, button_width, button_height)
        self._add_button(sawmill_rect, "Sawmill", lambda: self._purchase_building("sawmill"), COLORS['silicon'])
        button_x += button_width + button_spacing
        
        warehouse_rect = self.scale_rect(button_x, button_y, button_width, button_height)
        self._add_button(warehouse_rect, "Warehouse", lambda: self._purchase_building("warehouse"), COLORS['text_dim'])
        
        y = button_y + button_height + 30
        
        # Core loop reminder (smaller, less space)
        self._render_text("Fight → Die → Graveyard → Harvest → Survive → Repeat", x, y, COLORS['text_dim'], self.font_small)
        y += 30
        
        # Stats panel (better spacing)
        stats = self.game.get_game_stats()
        
        # Left column (wider spacing)
        left_x = x
        left_y = y
        line_height = 22  # Consistent line height
        
        # Resources
        self._render_text(f"Resources:", left_x, left_y, COLORS['text'], self.font_medium)
        left_y += line_height + 5
        self._render_text(f"Cycles: {stats['cycles']:.1f}/{stats['cycle_cap']:.1f}", left_x + 10, left_y, COLORS['cycles'], self.font_small)
        left_y += line_height
        self._render_text(f"Bitcoins: {stats['bitcoins']:.1f}", left_x + 10, left_y, COLORS['bitcoins'], self.font_small)
        left_y += line_height
        self._render_text(f"Silicon: {stats['silicon']:.1f}", left_x + 10, left_y, COLORS['silicon'], self.font_small)
        left_y += line_height + 10
        
        # Drones
        self._render_text(f"Drones:", left_x, left_y, COLORS['text'], self.font_medium)
        left_y += line_height + 5
        self._render_text(f"Total: {stats['total_drones']}", left_x + 10, left_y, COLORS['text'], self.font_small)
        left_y += line_height
        self._render_text(f"Alive: {stats['alive_drones']}", left_x + 10, left_y, COLORS['success'], self.font_small)
        left_y += line_height
        self._render_text(f"Dead: {stats['dead_drones']}", left_x + 10, left_y, COLORS['danger'], self.font_small)
        left_y += line_height + 10
        
        # Jobs (with buttons to view)
        self._render_text(f"Jobs:", left_x, left_y, COLORS['text'], self.font_medium)
        left_y += line_height + 5
        gatherers = stats.get('gatherer_cycles', 0) + stats.get('gatherer_bitcoins', 0) + stats.get('gatherer_silicon', 0)
        self._render_text(f"Gatherers: {gatherers}", left_x + 10, left_y, COLORS['text'], self.font_small)
        left_y += line_height
        self._render_text(f"Defenders: {stats.get('defenders', 0)}", left_x + 10, left_y, COLORS['text'], self.font_small)
        left_y += line_height
        self._render_text(f"Merchants: {stats.get('merchants', 0)}", left_x + 10, left_y, COLORS['text'], self.font_small)
        
        # Right column (better spacing)
        right_x = int(BASE_WIDTH // 2 + 20)
        right_y = y
        
        # Graveyard (with button)
        self._render_text(f"Graveyard:", right_x, right_y, COLORS['text'], self.font_medium)
        right_y += line_height + 5
        graveyard_count = len(self.game.graveyard_manager.dead_drones)
        self._render_text(f"Dead: {graveyard_count}", right_x + 10, right_y, COLORS['text'], self.font_small)
        right_y += line_height + 10
        
        # Buildings (with button to view)
        self._render_text(f"Buildings:", right_x, right_y, COLORS['text'], self.font_medium)
        right_y += line_height + 5
        self._render_text(f"Total: {stats.get('total_buildings', 0)}", right_x + 10, right_y, COLORS['text'], self.font_small)
        right_y += line_height + 10
        
        # Research (with button)
        self._render_text(f"Research:", right_x, right_y, COLORS['text'], self.font_medium)
        right_y += line_height + 5
        self._render_text(f"Done: {stats.get('research_completed', 0)}/{stats.get('research_total', 0)}", right_x + 10, right_y, COLORS['text'], self.font_small)
        right_y += line_height
        if stats.get('research_active'):
            self._render_text(f"Active: Yes", right_x + 10, right_y, COLORS['accent'], self.font_small)
        else:
            self._render_text(f"Active: No", right_x + 10, right_y, COLORS['text_dim'], self.font_small)
        right_y += line_height + 10
        
        # Loot boxes (with button)
        self._render_text(f"Loot Boxes:", right_x, right_y, COLORS['text'], self.font_medium)
        right_y += line_height + 5
        self._render_text(f"Available: {self.game.loot_box_pool}", right_x + 10, right_y, COLORS['text'], self.font_small)
        right_y += line_height
        self._render_text(f"Cost: 100 cycles", right_x + 10, right_y, COLORS['text_dim'], self.font_small)
    
    def _render_drones_view(self):
        """Render drones list view"""
        y = 80
        x = 20
        
        # Title
        self._render_text("DRONES", x, y, COLORS['accent'], self.font_title)
        y += 60
        
        # List drones
        alive_drones = [d for d in self.game.drones if d.is_alive]
        
        if not alive_drones:
            self._render_text("No alive drones.", x, y, COLORS['text_dim'], self.font_medium)
            return
        
        # Column headers (adjusted spacing)
        header_y = y
        self._render_text("Name", x, header_y, COLORS['text'], self.font_medium)
        self._render_text("Job", x + 150, header_y, COLORS['text'], self.font_medium)
        self._render_text("HP", x + 280, header_y, COLORS['text'], self.font_medium)
        self._render_text("Stats", x + 380, header_y, COLORS['text'], self.font_medium)
        self._render_text("Rarity", x + 600, header_y, COLORS['text'], self.font_medium)
        y += 35
        
        # Draw separator (scaled)
        separator_y = int((y - 5) * self.scale_y)
        separator_x1 = int(x * self.scale_x)
        separator_x2 = int((BASE_WIDTH - 20) * self.scale_x)
        pygame.draw.line(self.screen, COLORS['border'], (separator_x1, separator_y), (separator_x2, separator_y), 1)
        y += 10
        
        # Render each drone
        max_drones = int((BASE_HEIGHT - 200) / 28)  # Calculate based on available space
        for idx, drone in enumerate(alive_drones[:max_drones]):
            scaled_y = int(y * self.scale_y)
            if scaled_y > self.window_height - self.scale_value(100):
                break
            
            # Highlight selected
            if idx == self.selected_drone_idx:
                highlight_rect = self.scale_rect(x - 5, y - 2, BASE_WIDTH - 40, 25)
                pygame.draw.rect(self.screen, (60, 80, 100), highlight_rect)
            
            # Add clickable buttons for common jobs
            button_start_x = x + 750
            button_width = 70
            button_height = 22
            button_spacing = 5
            
            # Quick job buttons
            gather_btn = self.scale_rect(button_start_x, y, button_width, button_height)
            self._add_button(gather_btn, "Gather", lambda idx=idx: self._quick_assign_job(idx, "gatherer_cycles"), COLORS['success'])
            
            defend_btn = self.scale_rect(button_start_x + button_width + button_spacing, y, button_width, button_height)
            self._add_button(defend_btn, "Defend", lambda idx=idx: self._quick_assign_job(idx, "defending"), COLORS['danger'])
            
            # Assign button (opens menu)
            assign_btn = self.scale_rect(button_start_x + (button_width + button_spacing) * 2, y, button_width, button_height)
            self._add_button(assign_btn, "Assign", lambda idx=idx: self._assign_drone_job(idx), COLORS['accent'])
            
            # Name (clickable to select)
            name = drone.get_display_name() if hasattr(drone, 'get_display_name') else drone.name
            if drone.is_unique:
                name_color = COLORS['accent']
            else:
                name_color = COLORS['text']
            # Name is clickable (invisible button overlay)
            name_rect = self.scale_rect(x, y, 140, 25)
            # Store click handler separately since we render text manually
            if name_rect.collidepoint(pygame.mouse.get_pos()):
                # Highlight on hover
                hover_rect = self.scale_rect(x - 2, y - 1, 142, 27)
                pygame.draw.rect(self.screen, (40, 50, 60), hover_rect)
            self._render_text(name[:15], x, y, name_color, self.font_small)
            
            # Job
            job = drone.current_job or "merchant"
            self._render_text(job[:12], x + 150, y, COLORS['text'], self.font_small)
            
            # HP
            hp_color = COLORS['success'] if drone.hp > drone.max_hp * 0.5 else COLORS['warning'] if drone.hp > drone.max_hp * 0.25 else COLORS['danger']
            hp_text = f"{drone.hp:.0f}/{drone.max_hp:.0f}"
            self._render_text(hp_text, x + 280, y, hp_color, self.font_small)
            
            # Stats (abbreviated)
            stats_str = f"S:{drone.stats.get('STR', 0)} D:{drone.stats.get('DEX', 0)} C:{drone.stats.get('CON', 0)}"
            self._render_text(stats_str, x + 380, y, COLORS['text_dim'], self.font_small)
            
            # Rarity
            if drone.rarity:
                rarity_text = drone.rarity.value.upper()[:4]
                rarity_colors = {
                    'normal': COLORS['text'],
                    'rare': COLORS['accent'],
                    'magical': (150, 100, 255),
                    'legendary': (255, 200, 0),
                    'unique': COLORS['success']
                }
                rarity_color = rarity_colors.get(drone.rarity.value, COLORS['text'])
                self._render_text(rarity_text, x + 600, y, rarity_color, self.font_small)
            else:
                self._render_text("WILD", x + 600, y, COLORS['text_dim'], self.font_small)
            
            y += 28
        
        if len(alive_drones) > max_drones:
            self._render_text(f"... and {len(alive_drones) - max_drones} more", x, y, COLORS['text_dim'], self.font_small)
    
    def _quick_assign_job(self, drone_idx: int, job: str):
        """Quickly assign a common job"""
        alive_drones = [d for d in self.game.drones if d.is_alive]
        if 0 <= drone_idx < len(alive_drones):
            drone = alive_drones[drone_idx]
            self.game.assign_job(drone.id, job.lower())
            print(f"Assigned {drone.name} to {job}")
    
    def _assign_drone_job(self, drone_idx: int):
        """Show job selection menu"""
        alive_drones = [d for d in self.game.drones if d.is_alive]
        if 0 <= drone_idx < len(alive_drones):
            self.selected_drone_idx = drone_idx
            # For now, open input - later can be a dropdown menu
            self.input_mode = True
            self.input_text = ""
            self.input_callback = lambda job: self._do_assign_job(drone_idx, job)
    
    def _do_assign_job(self, drone_idx: int, job: str):
        """Actually assign the job"""
        alive_drones = [d for d in self.game.drones if d.is_alive]
        if 0 <= drone_idx < len(alive_drones):
            drone = alive_drones[drone_idx]
            self.game.assign_job(drone.id, job.lower())
            print(f"Assigned {drone.name} to {job}")
    
    def _render_buildings_view(self):
        """Render buildings view"""
        y = 80
        x = 20
        
        # Title
        self._render_text("BUILDINGS", x, y, COLORS['accent'], self.font_title)
        y += 60
        
        # List buildings with buy buttons
        stats = self.game.get_game_stats()
        buildings = self.game.building_manager.buildings
        
        for building_type, count in buildings.items():
            building_name = building_type.value.replace('_', ' ').title()
            
            # Building info
            self._render_text(f"{building_name}: {count}", x, y, COLORS['text'], self.font_medium)
            
            # Buy button
            buy_rect = self.scale_rect(x + 200, y, 80, 25)
            cost = self.game.building_manager.calculate_cost(building_type)
            button_text = f"Buy ({cost})"
            self._add_button(buy_rect, button_text, lambda bt=building_type: self.game.purchase_building(bt), COLORS['success'])
            
            y += 35
    
    def _render_research_view(self):
        """Render research/tech tree view"""
        y = 80
        x = 20
        
        # Title
        self._render_text("RESEARCH", x, y, COLORS['accent'], self.font_title)
        y += 60
        
        # Active research
        stats = self.game.get_game_stats()
        if stats.get('research_active'):
            research_info = self.game.research_manager.get_research_progress()
            if research_info:
                self._render_text(f"Researching: {research_info['tech_name']}", x, y, COLORS['accent'], self.font_medium)
                y += 30
                progress = research_info['progress']
                self._render_text(f"Progress: {progress:.1f}%", x, y, COLORS['text'], self.font_small)
                y += 40
        
        # Available techs
        self._render_text("Available Technologies:", x, y, COLORS['text'], self.font_medium)
        y += 30
        
        available = self.game.research_manager.get_available_techs(len(self.game.drones))
        for tech in available[:10]:  # Show first 10
            status = "RESEARCHED" if tech.researched else "AVAILABLE"
            color = COLORS['text_dim'] if tech.researched else COLORS['text']
            self._render_text(f"  {tech.name} - {status}", x, y, color, self.font_small)
            y += 25
    
    def _render_text(self, text: str, x: int, y: int, color: tuple, font: pygame.font.Font):
        """Helper to render text (coordinates are in base resolution, auto-scaled)"""
        scaled_x = int(x * self.scale_x)
        scaled_y = int(y * self.scale_y)
        text_surf = font.render(str(text), True, color)
        self.screen.blit(text_surf, (scaled_x, scaled_y))
    
    def _open_loot_box(self):
        """Open a loot box"""
        result = self.game.open_loot_box()
        if result is None:
            print("Cannot afford loot box (need 100 cycles and box in pool)")
        else:
            drone = result.get('drone')
            if drone:
                print(f"Opened loot box: {drone.name}")
    
    def _start_building_input(self):
        """Start input mode for building purchase"""
        self.input_mode = True
        self.input_text = ""
        self.input_callback = self._purchase_building
    
    def _purchase_building(self, building_name: str):
        """Purchase a building from input"""
        from game_systems.buildings import BuildingType
        try:
            building = BuildingType(building_name.lower())
            success = self.game.purchase_building(building)
            if success:
                print(f"Built {building_name}")
            else:
                print(f"Failed to build {building_name}")
        except ValueError:
            print(f"Unknown building: {building_name}")
    
    def _start_command_input(self):
        """Start input mode for command"""
        self.input_mode = True
        self.input_text = ""
        self.input_callback = self._execute_command
    
    def _execute_command(self, command: str):
        """Execute a command from input"""
        parts = command.strip().split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        # Handle commands
        if cmd == "assign" and len(args) >= 2:
            try:
                idx = int(args[0])
                job = args[1]
                drone = self.game.drones[idx] if 0 <= idx < len(self.game.drones) else None
                if drone:
                    self.game.assign_job(drone.id, job)
                    print(f"Assigned {drone.name} to {job}")
            except (ValueError, IndexError):
                print("Invalid assign command: assign <idx> <job>")
        
        elif cmd == "hatch" or cmd == "loot":
            self._open_loot_box()
        
        elif cmd == "save":
            self.game.save_game()
            print("Game saved")
        
        elif cmd == "help":
            print("Commands: assign <idx> <job>, hatch, save, help")
    
    def _render_input_box(self):
        """Render input box for text input"""
        # Draw input box at bottom
        input_rect = self.scale_rect(20, BASE_HEIGHT - 100, BASE_WIDTH - 40, 40)
        pygame.draw.rect(self.screen, COLORS['panel'], input_rect)
        pygame.draw.rect(self.screen, COLORS['accent'], input_rect, 2)
        
        # Draw prompt
        prompt = "> "
        prompt_surf = self.font_medium.render(prompt, True, COLORS['text'])
        self.screen.blit(prompt_surf, (input_rect.x + 10, input_rect.centery - prompt_surf.get_height() // 2))
        
        # Draw input text
        text_surf = self.font_medium.render(self.input_text, True, COLORS['text'])
        self.screen.blit(text_surf, (input_rect.x + 40, input_rect.centery - text_surf.get_height() // 2))
        
        # Draw cursor
        cursor_x = input_rect.x + 40 + text_surf.get_width()
        cursor_rect = pygame.Rect(cursor_x, input_rect.centery - 10, 2, 20)
        pygame.draw.rect(self.screen, COLORS['text'], cursor_rect)

