# QA Plan: Custom Icon System

## 1. Goal
Ensure all UI emojis are replaced with a consistent, functional icon system without regressions.

## 2. Test Scenarios

### 2.1 UI Verification
- **Scenario:** Verify all icons on the Dashboard.
- **Expected:** `ADD` and `DELETE` icons are visible and functional.
- **Scenario:** Verify icons in the Inventory screen.
- **Expected:** `BACK` and `ADD` icons are correctly rendered.
- **Scenario:** Verify icons in the Products screen.
- **Expected:** `BACK`, `ADD`, `DELETE`, and `SETTINGS` icons are functional.
- **Scenario:** Verify icon in the Sidebar/Navigation.
- **Expected:** `SETTINGS` icon appears correctly in the navigation.

### 2.2 Functional Regression
- **Test:** Click the `BACK` icon button in Inventory/Products.
- **Expected:** Navigation back to the main list works.
- **Test:** Click the `ADD` icon button in Dashboard/Inventory/Products.
- **Expected:** The corresponding modal or expander opens.
- **Test:** Click the `DELETE` icon button.
- **Expected:** The deletion logic is triggered correctly.

## 3. Automation
- Create a unit test in `tests/unit/test_ui_icons.py` to ensure the `Icons` registry contains all expected keys.
- Run `pipeline.sh` to ensure no regressions in existing tests.
