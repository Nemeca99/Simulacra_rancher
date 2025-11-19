# UI Template Quick Start

## What We Built

A **template-based UI** using `pygame-gui` library. This gives you:
- ✅ Pre-built, professional widgets
- ✅ No text overlap issues
- ✅ Easy to expand by copying template code
- ✅ All game functionality integrated

## Files

- **`ui/pygame_gui_template.py`** - Template UI (base code you can copy from)
- **`ui_game_template.py`** - Run this to use template UI
- **`ui/pygame_ui.py`** - Original custom UI (kept for reference)

## Run It

```bash
python ui_game_template.py
```

## How to Expand (Copy Template Code)

### Example: Adding a New Button

Look at the existing buttons in `_create_ui()`:

```python
# Copy this pattern:
self.new_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect(20, 200, 120, 40),  # x, y, width, height
    text="My Button",
    manager=self.ui_manager,
    container=self.content_panel
)

# Then handle clicks in _handle_ui_event():
elif event.ui_element == self.new_button:
    # Do something
    self.status_label.set_text("Button clicked!")
```

### Example: Adding a Dropdown Menu

```python
# In _create_ui():
self.job_dropdown = pygame_gui.elements.UIDropDownMenu(
    relative_rect=pygame.Rect(20, 300, 200, 30),
    options_list=['gatherer_cycles', 'defending', 'merchant'],
    starting_option='merchant',
    manager=self.ui_manager,
    container=self.content_panel
)

# In _handle_ui_event():
elif event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
    if event.ui_element == self.job_dropdown:
        selected_job = event.text
        # Assign job to selected drone
```

### Example: Adding a Text Input

```python
# In _create_ui():
self.name_input = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect(20, 350, 200, 30),
    manager=self.ui_manager,
    container=self.content_panel
)

# Get text:
name = self.name_input.get_text()
```

## Available Widgets (Copy These Patterns)

All from `pygame_gui.elements`:

- `UIButton` - Clickable buttons
- `UILabel` - Text labels  
- `UIPanel` - Container panels
- `UITextBox` - Multi-line HTML text
- `UITextEntryLine` - Text input
- `UIDropDownMenu` - Dropdown menus
- `UISelectionList` - Scrollable lists
- `UIHorizontalSlider` - Sliders
- `UICheckBox` - Checkboxes
- `UIProgressBar` - Progress bars
- `UIWindow` - Draggable windows

## Current Features

✅ Top bar with resources (auto-updates)  
✅ Navigation buttons (Overview, Drones, Buildings, Research)  
✅ Action buttons (Hatch, Save, Buy Buildings)  
✅ Stats display (scrollable HTML text)  
✅ Drones list (scrollable selection list)  
✅ Status messages  
✅ View switching  

## Next Steps

1. **Add more buttons** - Copy button pattern, add to `_create_ui()`, handle in `_handle_ui_event()`
2. **Add dropdowns** - For job selection, building types, etc.
3. **Add text inputs** - For naming drones, entering commands
4. **Add windows** - For detailed drone info, settings, etc.
5. **Customize theme** - Create `theme.json` for colors/styling

## Documentation

- Full pygame-gui docs: https://pygame-gui.readthedocs.io/
- Template guide: `docs/UI_TEMPLATE_GUIDE.md`

---

**The template is your foundation - copy code patterns to expand!** 🎨

