# Design Document: Bold Product Prices

## Problem Statement
The user wants product prices in the product list to be more visible by making them bold.

## Proposed Changes

### UI Update
In `src/ui/products.py`, the product list currently displays prices using `st.caption`, which renders small, gray text. I will modify this to use bold formatting.

Specifically, the line:
```python
st.caption(f"Precio Venta: ${price:.2f}")
```
will be changed to highlight the price. To maintain the "caption" style (small text) but add emphasis, I can use markdown within `st.markdown` or continue using `st.caption` if it supports markdown (which it does in some Streamlit versions, but `st.write` or `st.markdown` with a specific format is safer for bolding).

Actually, `st.caption` supports markdown. So `st.caption(f"Precio Venta: **${price:.2f}**")` should work.

### Affected Files
- `src/ui/products.py`: The `render_product_grid` function.

## Verification Plan

### Manual Verification
1. Run the application.
2. Navigate to the "Productos" module.
3. Verify that the "Precio Venta" for each product is rendered in bold.

### Automated Testing
Since this is a purely cosmetic UI change in a Streamlit component, traditional unit tests for the visual output are not applicable. However, I will ensure that the application still boots and the `CatalogService` continues to provide the correct data.
