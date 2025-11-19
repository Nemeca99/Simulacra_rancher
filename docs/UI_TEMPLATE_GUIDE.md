# UI Template Guide - Using pygame-gui

## Overview

We're using **pygame-gui** as our base template. This gives us:
- ✅ Pre-built, tested UI components
- ✅ Professional-looking widgets
- ✅ Easy to expand by copying template code
- ✅ Themes and styling support
- ✅ Better text rendering (no overlap issues!)

## Files

- **`ui/pygame_gui_template.py`** - Template-based UI using pygame-gui
- **`ui_game_template.py`** - Entry point for template UI
- **`ui/pygame_ui.py`** - Original custom UI (kept for reference)

## Running the Template UI

```bash
python ui_game_template.py
```

## How to Expand the Template

### 1. Adding New Buttons

Copy this pattern:

```python
self.new_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect(x, y, width, height),
    text="Button Text",
    manager=self.ui_manager,
    container=self.content_panel  # or other panel
)

# Then handle in _handle_ui_event:
elif event.ui_element == self.new_button:
    # Do something
    pass
```

### 2. Adding New Panels

```python
self.new_panel = pygame_gui.elements.UIPanel(
    relative_rect=pygame.Rect(x, y, width, height),
    manager=self.ui_manager
)
```

### 3. Adding Text Labels

```python
self.new_label = pygame_gui.elements.UILabel(
    relative_rect=pygame.Rect(x, y, width, height),
    text="Label Text",
    manager=self.ui_manager,
    container=self.content_panel
)

# Update text:
self.new_label.set_text("New text")
```

### 4. Adding Dropdowns

```python
self.dropdown = pygame_gui.elements.UIDropDownMenu(
    relative_rect=pygame.Rect(x, y, width, height),
    options_list=['Option 1', 'Option 2', 'Option 3'],
    starting_option='Option 1',
    manager=self.ui_manager,
    container=self.content_panel
)
```

### 5. Adding Scrollable Lists

```python
self.list = pygame_gui.elements.UISelectionList(
    relative_rect=pygame.Rect(x, y, width, height),
    item_list=['Item 1', 'Item 2', 'Item 3'],
    manager=self.ui_manager,
    container=self.content_panel
)

# Update list:
self.list.set_item_list(['New', 'Items', 'Here'])
```

### 6. Adding Text Input

```python
self.text_input = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect(x, y, width, height),
    manager=self.ui_manager,
    container=self.content_panel
)

# Get text:
text = self.text_input.get_text()
```

## Available Widgets (from pygame-gui template)

- **UIButton** - Clickable buttons
- **UILabel** - Text labels
- **UIPanel** - Container panels
- **UITextBox** - Multi-line text with HTML support
- **UITextEntryLine** - Single-line text input
- **UIDropDownMenu** - Dropdown menus
- **UISelectionList** - Scrollable selection lists
- **UIHorizontalSlider** - Sliders
- **UICheckBox** - Checkboxes
- **UIRadioButton** - Radio buttons
- **UIWindow** - Draggable windows
- **UIProgressBar** - Progress bars

## Customizing Themes

Create a `theme.json` file to customize colors and styles:

```json
{
    "UIButton": {
        "colours": {
            "normal_bg": "#2B2B2B",
            "hovered_bg": "#3B3B3B",
            "active_bg": "#1B1B1B",
            "normal_text": "#FFFFFF",
            "hovered_text": "#FFFFFF",
            "active_text": "#FFFFFF"
        }
    }
}
```

## Benefits of Template Approach

1. **No text overlap** - pygame-gui handles text rendering properly
2. **Professional look** - Pre-styled widgets
3. **Easy expansion** - Copy widget code patterns
4. **Maintained library** - Updates and bug fixes
5. **Documentation** - Full docs at https://pygame-gui.readthedocs.io/

## Migration from Custom UI

The template UI (`pygame_gui_template.py`) has the same functionality as the custom UI:
- ✅ Top bar with resources
- ✅ Navigation buttons
- ✅ Overview view with stats
- ✅ Drones view with list
- ✅ Action buttons (hatch, save, buy buildings)
- ✅ Status messages

You can gradually add more features by copying widget patterns from the pygame-gui documentation.

---

**Last Updated:** 2025-11-10  
**Template Library:** pygame-gui v0.6.0+

