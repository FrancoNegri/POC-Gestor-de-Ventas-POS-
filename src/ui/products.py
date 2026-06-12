import streamlit as st
import pandas as pd
from src.services.catalog_service import CatalogService
from src.services.inventory_service import InventoryService
from src.models import Product, Ingredient, Recipe
from src.ui.icons import Icons

def render_product_detail_view(product_id, session):
    """Full-page view to show and edit recipe details."""
    service = CatalogService(session)
    inventory_service = InventoryService(session)

    p_selected = service.get_product_by_id(product_id)
    if not p_selected:
        st.error("Product not found.")
        if st.button("Back to Catalog", icon=":material/arrow_back:"):
            st.query_params.clear()
            st.rerun()
        return

    # Header with Navigation
    c_nav1, c_nav2 = st.columns([4, 1])
    if c_nav1.button("Back to Catalog", icon=":material/arrow_back:"):
        del st.query_params["p_id"]
        st.rerun()

    if c_nav2.button("Delete", type="secondary", icon=":material/delete:", use_container_width=True):
        try:
            service.delete_product(p_selected.id)
            del st.query_params["p_id"]
            st.rerun()
        except Exception as e:
            st.error(f"Could not delete: {e}")

    icon_type = ":material/receipt_long:" if p_selected.is_intermediate else ":material/bakery_dining:"
    st.markdown(f"### {icon_type} {p_selected.name}", unsafe_allow_html=True)
    st.markdown("---")

    breakdown = service.get_recipe_breakdown(p_selected.id)

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("Recipe Composition")
        if breakdown:
            # Responsive Card List for Recipe Composition
            for b in breakdown:
                with st.container(border=True):
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        st.write(f"**{b['name']}**")
                        st.caption(f"{b['type']}")
                        st.caption(f"Quantity: {b['quantity']:g} {b['unit']}")
                        st.caption(f"Unit Cost: ${b['unit_cost']:.2f}")
                    with c2:
                        st.write("") # Vertical alignment spacing
                        st.write(f"Cost: **${b['subtotal']:.2f}**")

            st.divider()

            with st.expander("Edit Components", expanded=False, icon=":material/edit:"):
                st.markdown("**Remove Item**")
                item_to_remove_name = st.selectbox(
                    "Select item to remove",
                    [b["name"] for b in breakdown],
                    key="edit_del_sel"
                )
                if st.button("Remove from Recipe", icon=":material/remove_circle:"):
                    rid = next(b["id"] for b in breakdown if b["name"] == item_to_remove_name)
                    service.remove_recipe_item(rid)
                    st.rerun()

                st.divider()

                st.markdown("**Add New Item**")
                e_c1, e_c2, e_c3 = st.columns([1, 2, 1])
                e_type = e_c1.radio("Type", ["Ingredient", "Sub-Product"], key="edit_add_type")

                if e_type == "Ingredient":
                    e_items = inventory_service.get_all_active_ingredients()
                    e_options = {i.name: (i.id, i.unit) for i in e_items}
                else:
                    e_items = service.get_all_active_products()
                    e_options = {i.name: (i.id, i.yield_unit) for i in e_items if i.id != p_selected.id}

                if e_options:
                    e_target = e_c2.selectbox("Resource", list(e_options.keys()), key="edit_add_target")
                    e_unit = e_options[e_target][1]
                    e_qty = e_c3.number_input(f"Qty ({e_unit})", value=1.0, min_value=0.0, step=0.1, key="edit_add_qty")

                    if st.button("Add to this Recipe", icon=":material/add_circle:"):
                        try:
                            target_id, _ = e_options[e_target]
                            if e_type == "Ingredient":
                                service.add_recipe_item(p_selected.id, e_qty, ingredient_id=target_id)
                            else:
                                service.add_recipe_item(p_selected.id, e_qty, sub_product_id=target_id)
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
        else:
            st.warning("This product has no ingredients assigned.")

    with col_right:
        st.subheader("Cost Analysis")
        dialog_cache = {}
        final_cost = service.get_product_cost(p_selected.id, _cache=dialog_cache)
        cost_with_extras = final_cost * (1 + p_selected.labor_cost + p_selected.waste_rate)
        suggested_price = service.get_suggested_price(p_selected.id, _cache=dialog_cache)

        with st.container(border=True):
            # Show Total Recipe Cost first if yield != 1
            total_recipe_cost = final_cost * p_selected.yield_amount
            if p_selected.yield_amount != 1:
                c_yield_a, c_yield_b = st.columns([2, 1])
                c_yield_a.write(f"Yield:")
                c_yield_b.write(f"**{p_selected.yield_amount:g} {p_selected.yield_unit}**")

                c_total_a, c_total_b = st.columns([2, 1])
                c_total_a.write(f"Total Recipe Cost:")
                c_total_b.write(f"**${total_recipe_cost:.2f}**")
                st.divider()

            c_row1_a, c_row1_b = st.columns([2, 1])
            c_row1_a.write(f"Raw Material Cost ({p_selected.yield_unit}):")
            c_row1_b.write(f"**${final_cost:.2f}**")

            c_row2_a, c_row2_b = st.columns([2, 1])
            c_row2_a.write(f"Labor ({p_selected.labor_cost*100:g}%):")
            c_row2_b.write(f"**+ ${final_cost * p_selected.labor_cost:.2f}**")

            c_row_m_a, c_row_m_b = st.columns([2, 1])
            c_row_m_a.write(f"Waste ({p_selected.waste_rate*100:g}%):")
            c_row_m_b.write(f"**+ ${final_cost * p_selected.waste_rate:.2f}**")

            st.divider()

            c_row3_a, c_row3_b = st.columns([2, 1])
            c_row3_a.markdown("**Cost + Extras:**")
            c_row3_b.markdown(f"**${cost_with_extras:.2f}**")

            c_row4_a, c_row4_b = st.columns([2, 1])
            c_row4_a.write(f"Profit ({p_selected.profit_margin:g}x):")
            raw_price = cost_with_extras * p_selected.profit_margin
            c_row4_b.write(f"**+ ${raw_price - cost_with_extras:.2f}**")

            st.write("")
            st.error(f"#### Suggested: ${suggested_price:.2f}")

        with st.expander("Edit Parameters", expanded=True, icon=":material/settings:"):
            # Yield and Unit
            c_e1, c_e2 = st.columns([1, 1])
            new_yield = c_e1.number_input("Yield", value=float(p_selected.yield_amount), min_value=0.01, step=0.1)

            units_list = ["pc.", "kg", "gr", "lt", "ml", "tray"]
            unit_index = units_list.index(p_selected.yield_unit) if p_selected.yield_unit in units_list else 0
            new_unit = c_e2.selectbox("Unit", units_list, index=unit_index)

            new_margin = st.number_input("Profit Multiplier", value=p_selected.profit_margin, step=0.1)
            new_labor = st.number_input("Labor", value=p_selected.labor_cost, step=0.05)
            new_waste = st.number_input("Waste", value=p_selected.waste_rate, step=0.05)

            if st.button("SAVE PARAMETERS", use_container_width=True, type="primary", icon=":material/save:"):
                p_selected.yield_amount = new_yield
                p_selected.yield_unit = new_unit
                p_selected.profit_margin = new_margin
                p_selected.labor_cost = new_labor
                p_selected.waste_rate = new_waste
                session.commit()
                st.success("Parameters updated")
                st.rerun()

def render_products_module(session, only_intermediate=None):
    # Check if a specific product is requested via URL
    if "p_id" in st.query_params:
        render_product_detail_view(int(st.query_params["p_id"]), session)
        return

    # Header and logic based on filter
    if only_intermediate:
        st.markdown(f"### Recipe Management", unsafe_allow_html=True)
        st.caption("Manage intermediate preparations and bases.")
    else:
        st.markdown(f"### Product Catalog", unsafe_allow_html=True)
        st.caption("Manage final products intended for sale.")

    service = CatalogService(session)
    inventory_service = InventoryService(session)

    if "show_dialog_for" not in st.session_state:
        st.session_state.show_dialog_for = None

    # --- CREATION AREA ---
    expander_label = "Create New Item"
    if only_intermediate:
        expander_label = "Create New Recipe / Intermediate"
    else:
        expander_label = "Create New Final Product"

    with st.expander(expander_label, icon=":material/add_circle:"):
        if "draft_recipe" not in st.session_state:
            st.session_state.draft_recipe = []

        c1, c2, c3, c4, c5, c6 = st.columns([2, 1, 1, 1, 1, 1])
        p_name = c1.text_input("Name (e.g.: Sandwich Cookie, Base Dough)", key="np_name")
        p_yield = c2.number_input("Yield", value=1.0, min_value=0.0, step=0.1, key="np_yield")
        p_yield_unit = c3.selectbox("Unit", ["pc.", "kg", "gr", "lt", "ml", "tray"], key="np_yield_unit")
        p_margin = c4.number_input("Profit Multiplier", value=1.0, min_value=0.0, step=0.1, key="np_margin", help="E.g.: 3.45")
        p_labor = c5.number_input("Labor", value=0.85, min_value=0.0, step=0.05, key="np_labor")
        p_waste = c6.number_input("Waste", value=0.1, min_value=0.0, step=0.05, key="np_waste")

        # Default value for checkbox based on filter
        default_is_sub = True if only_intermediate is True else False
        is_sub = st.checkbox("Is a sub-recipe (not sold on its own)", value=default_is_sub, key="np_is_sub")

        st.divider()
        st.markdown("#### Recipe Composition")
        r_c1, r_c2, r_c3, r_c4 = st.columns([1, 2, 1, 1])
        res_type = r_c1.radio("Type", ["Ingredient", "Sub-Product"], horizontal=True, key="np_res_type")

        if res_type == "Ingredient":
            items = inventory_service.get_all_active_ingredients()
            options = {i.name: (i.id, i.unit) for i in items}
        else:
            items = service.get_all_active_products()
            options = {i.name: (i.id, i.yield_unit) for i in items}

        target_name = r_c2.selectbox("Select Resource", list(options.keys()) if options else ["No options"])
        selected_unit = options[target_name][1] if options and target_name != "No options" else ""
        qty = r_c3.number_input(f"Quantity ({selected_unit})", value=1.0, min_value=0.0, step=0.1, key="np_qty_input")

        if r_c4.button("Add to List", use_container_width=True, icon=":material/add:"):
            if options and target_name != "No options":
                target_id, unit = options[target_name]
                st.session_state.draft_recipe.append({
                    "type": res_type, "id": target_id, "name": target_name, "unit": unit, "qty": qty
                })
                st.rerun()

        if st.session_state.draft_recipe:
            st.markdown("##### Draft Item List")
            for idx, item in enumerate(st.session_state.draft_recipe):
                dc1, dc2, dc3, dc4, dc5 = st.columns([1, 2, 1, 1, 0.5])
                dc1.write(item["type"])
                dc2.write(item["name"])
                dc3.write(f"{item['qty']}")
                dc4.write(item["unit"])
                if dc5.button("❌", key=f"del_draft_{idx}", help="Remove item"):
                    st.session_state.draft_recipe.pop(idx)
                    st.rerun()

            if st.button("Clear All", icon=":material/delete_sweep:"):
                st.session_state.draft_recipe = []
                st.rerun()

        if st.button("SAVE COMPLETE ITEM", type="primary", use_container_width=True, icon=":material/save:"):
            if p_name and st.session_state.draft_recipe:
                try:
                    service.create_product_with_recipe(
                        p_name, p_yield, p_yield_unit,
                        p_margin, is_sub, st.session_state.draft_recipe,
                        labor_cost=p_labor, waste_rate=p_waste
                    )

                    st.session_state.draft_recipe = []
                    st.success(f"Item '{p_name}' created.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    st.divider()

    # --- MANAGEMENT & SEARCH AREA ---
    search_query = st.text_input("Search by name...", placeholder="E.g.: Sandwich Cookie, Base Dough...", key="prod_search").strip().lower()
    st.subheader("Catalog Explorer")

    all_prods = service.get_all_active_products()
    filtered_prods = all_prods
    if search_query:
        filtered_prods = [p for p in filtered_prods if search_query.lower() in p.name.lower()]

    final_prods = [p for p in filtered_prods if not p.is_intermediate]
    sub_prods = [p for p in filtered_prods if p.is_intermediate]

    def render_product_grid(title, prods_list):
        st.markdown(f"#### {title}")
        if prods_list:
            # Shared cache for the whole grid to avoid redundant DB/Recursive calls
            shared_cache = {}

            # Scrollable Container
            with st.container(height=350):
                for p in prods_list:
                    cost = service.get_product_cost(p.id, _cache=shared_cache)

                    with st.container(border=True):
                        # Responsive List Item: Info + Action
                        col_info, col_btn = st.columns([4, 1])
                        with col_info:
                            st.write(f"### {p.name}")
                            st.write("---")

                            # Group 1: Production
                            st.markdown(f"**{Icons.render(Icons.INVENTORY, 18)} Production**", unsafe_allow_html=True)
                            st.caption(f"Yield: {p.yield_amount:g} {p.yield_unit}")

                            # Group 2: Costs
                            total_recipe_cost = cost * p.yield_amount
                            st.markdown(f"**{Icons.render(Icons.COSTS, 18)} Costs**", unsafe_allow_html=True)
                            st.caption(f"Recipe cost: ${total_recipe_cost:.2f}")
                            st.caption(f"Unit cost: ${cost:.2f}")

                            # Group 3: Dependents (Used in...)
                            dependents = service.get_product_dependents(p.id)
                            if dependents:
                                st.markdown(f"**{Icons.render(Icons.DEPENDENTS, 18)} Used in...**", unsafe_allow_html=True)
                                st.caption(", ".join(d.name for d in dependents))

                            # Group 4: Sale (Only for final products)
                            if not p.is_intermediate:
                                price = service.get_suggested_price(p.id, _cache=shared_cache)
                                margin_pct = ((price - cost) / price * 100) if price > 0 else 0

                                st.markdown(f"**{Icons.render(Icons.SELL, 18)} Sale**", unsafe_allow_html=True)
                                st.caption(f"Sale price: ${price:.2f}")
                                st.caption(f"Margin: {margin_pct:.0f}%")

                        if col_btn.button("View", key=f"inspect_{p.id}", use_container_width=True, icon=":material/visibility:"):
                            st.query_params["p_id"] = p.id
                            st.rerun()
        else:
            st.info(f"No matching items.")

    if only_intermediate:
        render_product_grid("Sub-recipes (Intermediates)", sub_prods)
    else:
        render_product_grid("Final Products (For Sale)", final_prods)
