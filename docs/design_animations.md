# Technical Design: Subtle UI Animations

## 1. Problem Statement
The current UI is functional but feels static. Adding subtle animations will improve the perceived quality and provide better visual feedback for user interactions, making the application feel more modern and "alive," which is a key goal for the prototype.

## 2. Proposed Changes
### 2.1. Page Transitions
Implement a fade-in animation for the main content area when switching between modules (POS, Products, Recipes, etc.). This will make the navigation feel smoother.

### 2.2. Dropdowns (st.selectbox)
Enhance the dropdowns with:
-   Smooth border-color and box-shadow transition on focus.
-   Subtle scaling or background change on hover.

### 2.3. Interactive Elements (Buttons & Cards)
-   **Buttons:** Add a slight lift effect (scale and shadow) on hover.
-   **Cards:** Add a "float" effect (subtle translate and shadow) on hover.
-   **Sidebar Items:** Improve the hover state for navigation items.

## 3. Implementation Details
The animations will be implemented using CSS injected via `st.markdown` in `app.py`.

### CSS Selectors
-   Main container: `div[data-testid="stMain"]` or specific module containers.
-   Dropdowns: `div[data-testid="stSelectbox"]` and its children.
-   Buttons: `.stButton > button`.
-   Cards: `div[data-testid="stVerticalBlockBorderWrapper"]`.

### Transition Values
-   Duration: 200ms - 300ms (subtle and fast).
-   Easing: `ease-in-out` or `cubic-bezier(0.4, 0, 0.2, 1)`.

## 4. Architectural Consistency
-   Follows the "Clean & Focused" mandate.
-   Maintains "Touch-First" responsiveness by ensuring animations don't interfere with interaction.
-   Uses standard Streamlit CSS injection patterns.

## 5. Alternatives Considered
-   **Lottie animations:** Too heavy for this POC.
-   **JavaScript-based animations:** Not natively supported by Streamlit without complex components; CSS is simpler and more performant for these requirements.
