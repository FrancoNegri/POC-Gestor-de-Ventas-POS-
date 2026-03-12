# Technical Design: Custom Icon System

## 1. Goal
Replace the current emoji-based UI elements with a consistent, custom icon set to improve visual clarity and professional aesthetic, especially for the tablet-oriented UI.

## 2. Rationalization
The current emojis (`⚙️`, `➕`, `❌`, etc.) are system-dependent and can vary in appearance across devices (tablet vs. desktop). Using SVG icons provides:
- **Consistency:** Uniform look across all platforms.
- **Visual Clarity:** Higher quality and better alignment with the app's brand.
- **Maintainability:** A central registry makes it easy to update or change the icon set globally.

## 3. Architecture
A new utility module `src/ui/icons.py` will serve as the Icon Registry. This follows the Single Responsibility Principle and promotes reuse.

### 3.1 Icon Registry Pattern
```python
class UIStatus:
    SETTINGS = "⚙️"  # For now, will be updated to SVG or Material icon
    ADD = "➕"
    DELETE = "❌"
    BACK = "⬅️"
    WARNING = "⚠️"
    SUCCESS = "✅"
    LOADING = "⏳"
```
Initially, we can use Streamlit's native Material icons (e.g., `:material/settings:`) if supported, or provide helper functions to render raw SVG if we want truly "custom" icons.

## 4. Implementation Plan
1. **Identify all emoji occurrences:** Already done (settings, add, delete, back, etc.).
2. **Create `src/ui/icons.py`:** Define constants for each UI action/state.
3. **Replace hardcoded emojis:** Update `app.py`, `src/ui/dashboard.py`, `src/ui/inventory.py`, `src/ui/products.py`, and `src/ui/settings.py`.
4. **Iterate on Icon Style:** Once the registry is in place, we can easily swap emojis for SVGs or Material icons without touching the logic in the UI files.

## 5. Testing Strategy
- **Visual Verification:** Manually check each screen (Dashboard, Inventory, Products, Settings) to ensure icons are rendered correctly.
- **Regression Testing:** Ensure button functionality (Back, Add, Delete) remains intact.
- **Unit Test:** Add a test to ensure `src/ui/icons.py` correctly maps all required keys.
