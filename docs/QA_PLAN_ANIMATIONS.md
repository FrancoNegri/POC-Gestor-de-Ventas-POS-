# QA Plan: Subtle UI Animations

## 1. Testing Strategy
This change is purely visual and stylistic. Verification will focus on:
-   **Visual Integrity:** Ensuring animations are smooth and don't cause flicker or layout shifts.
-   **Performance:** Verifying that animations don't lag on tablet-sized screens.
-   **Usability:** Ensuring touch targets remain responsive and animations don't delay user interaction.

## 2. Test Scenarios

### Scenario 1: Page Transitions
-   **Action:** Click each navigation item in the sidebar (POS, Products, etc.).
-   **Expected Result:** The main content area should fade in smoothly (approx. 300ms) without flickering.

### Scenario 2: Dropdown Interaction
-   **Action:** Hover and click on a selectbox (e.g., in Inventory editing).
-   **Expected Result:** The border should transition smoothly to a focus color. The dropdown list should appear with a subtle animation (if supported by the browser/Streamlit version).

### Scenario 3: Button Hover/Active
-   **Action:** Hover over and click various buttons (Primary, Secondary).
-   **Expected Result:** A subtle scale-up and shadow increase on hover; a scale-down (press effect) on click.

### Scenario 4: Card Interactions
-   **Action:** Hover over a product or recipe card.
-   **Expected Result:** The card should lift slightly (approx. 2px - 4px) and gain a soft shadow.

### Scenario 5: Responsive Verification
-   **Action:** Resize the browser window to tablet dimensions (e.g., 1024x768).
-   **Expected Result:** Animations remain fluid and don't cause horizontal scrolling or layout breakages.

## 3. Automated Validation
While CSS is hard to unit test, we will:
-   Run `pipeline.sh` to ensure no regressions in functional tests.
-   Verify that `st.markdown` content is correctly injected in `app.py`.
