# Design Document: Configuration Panel & POS Discount Visibility

## 1. Objective
Provide a user-friendly interface to manage global system settings (specifically the cash discount) and ensure the POS UI provides immediate feedback on the impact of different payment methods.

## 2. Rationalization
Currently, the cash discount is hardcoded in `src/config.py` or manually set in the database. Users need a way to adjust this without technical intervention. Furthermore, the POS UI only applies the discount at the moment of closing the sale, which lacks transparency for the operator and the customer during the ordering process.

## 3. Proposed Changes

### 3.1 Service Layer: `src/services/config_service.py`
Create a new `ConfigService` to manage settings stored in the `Config` model.
- `get_config(key, default)`: Retrieves a value or returns the default from `settings`.
- `set_config(key, value)`: Updates or creates a configuration entry.
- `get_cash_discount()`: Specific helper for the discount.

### 3.2 UI Layer: Configuration Panel
Add a new menu item in `app.py` called "Configuración".
- Create `src/ui/settings.py` to host the `render_settings_module(session)` function.
- Include a numeric input (percentage) for the cash discount.
- Design: Large touch-friendly inputs as per `GEMINI.md`.

### 3.3 UI Layer: POS Dashboard (`src/ui/dashboard.py`)
Enhance the "Cerrar Mesa" section:
- Show the "Subtotal" (suggested price).
- Show the "Efectivo (con desc.)" price dynamically based on the current configuration.
- Ensure the dropdown for payment method is clear and its impact is visible before clicking "Cerrar y Cobrar".

## 4. Architectural Consistency
- Follows **Layered Architecture**: Model (`Config`) -> Service (`ConfigService`) -> UI (`settings.py`).
- **Minimalist Implementation**: Only adds what is necessary to fulfill the requirement.
- **TDD**: Tests will be added for the new service and verified in the pipeline.

## 5. Implementation Plan
1. Create `src/services/config_service.py`.
2. Add unit tests for `ConfigService` in `tests/unit/test_config_service.py`.
3. Create `src/ui/settings.py`.
4. Update `app.py` to include the new menu item.
5. Update `src/ui/dashboard.py` to display the discounted price.
6. Verify with `pipeline.sh`.
