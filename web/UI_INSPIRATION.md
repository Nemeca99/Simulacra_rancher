# UI Inspiration from Dark Desire (Degrees of Lewdity)

## Patterns We Can Adapt for Simulacra Rancher

### 1. **Responsive Stats Table** ✅
**Location:** `ui-stats.css`

**What it does:**
- Desktop: Traditional table layout
- Mobile (< 600px): Converts to card layout with labels

**Adaptation for Simulacra:**
- Use for drone stats display
- Show drone stats in table on desktop, cards on mobile
- Perfect for the "Drones" view we need to build

**Key CSS Pattern:**
```css
@media screen and (max-width: 600px) {
    .statsTable tr {
        display: block; /* Stack rows */
    }
    .statsTable td::before {
        content: attr(data-label); /* Show label before value */
        float: left;
    }
}
```

---

### 2. **Enhanced Tooltip System** ✅
**Location:** `tooltip.css`

**What it does:**
- Gradient backgrounds
- Gold borders
- Header/body structure
- Box shadows for depth

**Adaptation for Simulacra:**
- Enhance our current tooltips
- Add gradient backgrounds (dark theme)
- Better visual hierarchy

**Key Features:**
- `.tooltip-header` - Gold colored header
- `.tooltip-body` - Smaller font for details
- Box shadow for depth

---

### 3. **Number Sliders** ✅
**Location:** `number-slider.css`

**What it does:**
- Custom-styled range sliders
- Shows value next to slider
- Touch-friendly on mobile

**Adaptation for Simulacra:**
- Use for adjusting job assignments (how many drones per job)
- Training duration sliders
- Research speed adjustments
- Settings menu

**Key Features:**
- Custom thumb/track styling
- Value display with units (%)
- Mobile-friendly touch targets

---

### 4. **Clock/Time Display** ✅
**Location:** `clock.css`

**What it does:**
- Visual clock spinner
- Shows game time progression
- Animated hands

**Adaptation for Simulacra:**
- Show current game time
- Pulse phase indicator
- Visual representation of time passing
- Could show "next pulse in X hours"

---

### 5. **Mobile-First Breakpoints** ✅
**Pattern:** Extensive use of `@media (max-width: XXXpx)`

**Common Breakpoints Used:**
- `600px` - Mobile/tablet transition
- `500px` - Small mobile
- `400px` - Very small mobile
- `800px` - Tablet

**Adaptation for Simulacra:**
- We already use `768px` (good!)
- Could add more granular breakpoints:
  - `600px` - Large mobile
  - `480px` - Standard mobile
  - `360px` - Small mobile

---

### 6. **CSS Variable Theme System** ✅
**Location:** `theme.css`

**What it does:**
- Centralized color variables
- Easy theme switching
- Semantic color names

**Adaptation for Simulacra:**
- We already use CSS variables (good!)
- Could expand with more semantic names:
  - `--status-health`
  - `--status-danger`
  - `--status-warning`
  - `--tier-basic/advanced/expert` (we have these!)

---

### 7. **Animation System** ✅
**Location:** `animations.css`

**What it does:**
- Frame-based animations
- Smooth transitions
- Performance optimized

**Adaptation for Simulacra:**
- Add subtle animations to buttons
- Pulse effects for active actions
- Smooth transitions between views
- Loading indicators

---

## Implementation Priority

### High Priority (Easy Wins)
1. ✅ **Enhanced Tooltips** - Improve our existing tooltip system
2. ✅ **Responsive Stats Table** - For drone stats view
3. ✅ **Better Mobile Breakpoints** - More granular responsive design

### Medium Priority (Nice to Have)
4. **Number Sliders** - For job assignment controls
5. **Clock Display** - Visual time indicator
6. **Animation System** - Subtle UI polish

### Low Priority (Future)
7. **Advanced Theme System** - Multiple themes
8. **Complex Animations** - If we add visual elements

---

## Next Steps

1. **Enhance Tooltips** - Add gradients, better styling
2. **Build Drones View** - Use responsive stats table pattern
3. **Add Number Sliders** - For job assignment controls
4. **Improve Mobile Breakpoints** - More granular responsive design

---

## Notes

- **Don't copy directly** - Adapt to Simulacra's dark, minimal aesthetic
- **Keep it simple** - Simulacra is more minimal than DoL
- **Mobile-first** - Already doing this, but can improve
- **Performance** - Keep animations light, don't overdo it

