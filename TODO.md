# Project Roadmap & TODOs

This list tracks planned improvements and technical debt, prioritized for tablet-oriented development and architectural integrity.

## 🟢 Priority: High (Tablet & Usability)
- [x] **Product Unit Display:** In the POS view, show if a product is measured in units or grams (or other units) next to the quantity input.
- [x] **Historical Summary Totals:** Display Total, Cash, and Bank/Digital summaries in the Sales History UI for cash reconciliation.
- [x] **Inventory Search:** Add a global search bar to the "Inventory" view to filter ingredients by name across all providers/categories.
- [x] **Responsive List Design:** Removed tables in Inventory and Products modules for a card-like "List Item" approach (Tablet/Mobile first).
- [ ] **Unit Consistency:** Refine CSV seeds to include explicit `yield_unit` and `ingredient_unit` instead of relying on heuristics.
- [ ] **Quick Quantity Toggles:** In the POS dashboard, add "+" and "-" buttons next to the quantity input for faster tablet interaction.

## 🔵 Priority: QA & Validation
- [ ] **Functional Verification:** Manually verify all scenarios listed in `docs/QA_SCENARIOS.md`.
- [ ] **Negative Testing:** Implement automated tests for error cases (POS-01, CAT-01, CAT-02).
- [ ] **UI Robustness:** Add safeguards against rapid double-clicks in POS buttons (POS-04).
- [ ] **Data Integrity Audit:** Periodically verify that snapshots in History match historical recipe costs.

## 🟡 Priority: Medium (Logic & Infrastructure)
- [ ] **Robust UI Testing:** Implement `streamlit.testing.v1` to replace the removed smoke tests, ensuring UI rendering is validated in the pipeline.
- [ ] **Configuration Centralization:** Move hardcoded UI strings (categories, units, payment methods) to `src/config.py`.
- [ ] **Extended Cycle Detection:** Implement name-based cycle detection in `CatalogService` to handle edge cases during product creation/renaming.

## 🔵 Priority: Low (Features)
- [ ] **Stock Alerts:** Add `min_stock` and `current_stock` fields to the `Ingredient` model.
- [ ] **Historical Snapshots:** Enhance `Sale` items to include a full JSON snapshot of the recipe at the moment of sale for perfect auditability.
- [ ] **Bulk Actions:** Add ability to update ingredient prices in bulk via CSV upload.
