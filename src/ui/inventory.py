import streamlit as st
import pandas as pd
from src.services.inventory_service import InventoryService
from src.models import Ingredient
from src.ui.icons import Icons

CATEGORIES = ["Dairy", "Flours", "Fruits", "Vegetables", "Meats", "Dry Goods", "Other"]

def render_ingredient_detail_view(ingredient_id, session):
    """Full-page view to show and edit ingredient details."""
    service = InventoryService(session)
    ing = service.get_ingredient_by_id(ingredient_id)

    if not ing:
        st.error("Ingredient not found.")
        if st.button("Back to Inventory", icon=":material/arrow_back:"):
            st.query_params.clear()
            st.rerun()
        return

    # Header with Navigation
    c_nav1, c_nav2 = st.columns([4, 1])
    if c_nav1.button("Back to Inventory", icon=":material/arrow_back:"):
        del st.query_params["i_id"]
        st.rerun()

    if c_nav2.button("Delete", type="secondary", icon=":material/delete:", use_container_width=True):
        try:
            service.delete_ingredient(ing.id)
            del st.query_params["i_id"]
            st.rerun()
        except Exception as e:
            st.error(f"Could not delete: {e}")

    st.markdown(f"### :{Icons.render(Icons.INVENTORY, 20)}: {ing.name}", unsafe_allow_html=True)
    st.markdown("---")

    col_edit, col_info = st.columns([2, 1])

    with col_edit:
        st.subheader("Edit Details")
        with st.form("edit_ingredient_form"):
            new_name = st.text_input("Name", value=ing.name)
            new_cat = st.selectbox("Category", CATEGORIES,
                                 index=CATEGORIES.index(ing.category) if ing.category in CATEGORIES else 6)
            new_loc = st.text_input("Supplier / Location", value=ing.location if ing.location else "")

            st.markdown(f"##### {Icons.render(Icons.COSTS, 20)} Direct Costing", unsafe_allow_html=True)
            st.info("Updating the cost here automatically impacts every recipe that uses this ingredient.")
            new_unit = st.selectbox("Unit", ["gr", "kg", "ml", "lt", "pc."],
                                  index=["gr", "kg", "ml", "lt", "pc."].index(ing.unit) if ing.unit in ["gr", "kg", "ml", "lt", "pc."] else 0)
            new_cost = st.number_input("Cost per Unit ($)", value=float(ing.cost), min_value=0.0, step=0.1)

            if st.form_submit_button("SAVE CHANGES", use_container_width=True, type="primary"):
                try:
                    service.update_ingredient(ing.id, name=new_name, unit=new_unit, cost=new_cost, category=new_cat, location=new_loc)
                    st.success("Ingredient updated!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with col_info:
        st.subheader("Summary")
        with st.container(border=True):
            st.write(f"**Current cost:** ${ing.cost:.2f} / {ing.unit}")
            st.write(f"**Category:** {ing.category}")
            st.write(f"**Location:** {ing.location if ing.location else 'N/A'}")

            # Placeholder for usage in recipes (could be improved later)
            st.divider()
            st.caption("This cost is used as the basis for Suggested Price calculations in the catalog.")

def render_inventory_module(session):
    # Check if a specific ingredient is requested via URL
    if "i_id" in st.query_params:
        render_ingredient_detail_view(int(st.query_params["i_id"]), session)
        return

    st.markdown(f'<h3 style="display: flex; align-items: center;"> Inventory</h3>', unsafe_allow_html=True)
    service = InventoryService(session)

    # --- New Ingredient Form ---
    with st.expander("Add New Ingredient", expanded=False, icon=":material/add_circle:"):
        with st.form("new_ingredient", clear_on_submit=True):
            c1, c2 = st.columns([2, 1])
            i_name = c1.text_input("Name (e.g.: 0000 Flour)")
            i_cat = c2.selectbox("Category", CATEGORIES)

            i_loc = st.text_input("Supplier / Location")

            st.markdown(f"##### {Icons.render(Icons.COSTS, 20)} Costing", unsafe_allow_html=True)
            sc1, sc2, sc3 = st.columns(3)
            i_unit = sc1.selectbox("Unit", ["gr", "kg", "ml", "lt", "pc."])
            # Use number_input to trigger numeric keypad on tablets
            t_price = sc2.number_input("Total Price ($)", min_value=0.0, value=0.0, step=10.0)
            t_qty = sc3.number_input("Quantity", min_value=0.1, value=1.0, step=1.0)

            if st.form_submit_button("SAVE INGREDIENT", use_container_width=True):
                if i_name:
                    try:
                        service.create_ingredient(i_name, i_unit, t_price, t_qty, i_cat, i_loc)
                        st.success("Saved!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:
                    st.warning("Name is required.")

    # --- Search Filter ---
    search_query = st.text_input("Search ingredient...", placeholder="E.g.: Flour, Butter...", key="ing_search", icon=":material/search:").strip().lower()

    # --- Grouped Management Table ---
    st.subheader("Current Inventory")

    ings = service.get_all_active_ingredients()

    if ings:
        # Apply filter if there is a search query
        if search_query:
            ings = [i for i in ings if search_query in i.name.lower()]

        if not ings:
            st.info(f"No ingredients found matching '{search_query}'.")
            return

        # Grouping logic: Location -> Category -> [Items]
        groups = {}
        for i in ings:
            loc = i.location.strip() if i.location and i.location.strip() else "General / No Location"
            cat = i.category if i.category else "Other"
            if loc not in groups:
                groups[loc] = {}
            if cat not in groups[loc]:
                groups[loc][cat] = []
            groups[loc][cat].append(i)

        # Sort locations for consistency
        sorted_locs = sorted(groups.keys())

        for loc in sorted_locs:
            with st.container(border=True):
                st.markdown(f"### :material/location_on: {loc}")

                cats = groups[loc]
                sorted_cats = sorted(cats.keys())

                for cat in sorted_cats:
                    with st.expander(f"{cat} ({len(cats[cat])} items)", expanded=True, icon=":material/category:"):
                        for i in cats[cat]:
                            # Card-style List Item with Cookie Background (via CSS on border=True)
                            with st.container(border=True):
                                col_info, col_btn = st.columns([4, 1])
                                with col_info:
                                    st.write(f"**{i.name}**")
                                    st.write("---")
                                    st.caption(f"**Cost:** ${i.cost:.2f} / {i.unit}")
                                if col_btn.button("View", key=f"inspect_ing_{i.id}", use_container_width=True, help=f"View details for {i.name}", icon=":material/visibility:"):
                                    st.query_params["i_id"] = i.id
                                    st.rerun()
    else:
        st.info("No ingredients registered.")
