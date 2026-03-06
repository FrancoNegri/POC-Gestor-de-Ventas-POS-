import streamlit as st
import pandas as pd
from src.services.catalog_service import CatalogService
from src.services.inventory_service import InventoryService
from src.models import Product, Ingredient, Recipe

@st.dialog("📋 Detalle de Receta", width="large")
def show_recipe_dialog(product_id, service, inventory_service):
    """Pop-up modal to show and edit recipe details."""
    p_selected = service.get_product_by_id(product_id)
    if not p_selected:
        st.error("Producto no encontrado.")
        return

    c_d1, c_d2 = st.columns([3, 1])
    c_d1.markdown(f"#### {p_selected.name}")
    
    if c_d2.button("🗑️ Eliminar Producto", key="btn_del_dialog", type="secondary"):
        service.delete_product(p_selected.id)
        st.session_state.show_dialog_for = None
        st.rerun()

    breakdown = service.get_recipe_breakdown(p_selected.id)
    if breakdown:
        df_breakdown = pd.DataFrame(breakdown)
        df_breakdown = df_breakdown.rename(columns={
            "type": "Tipo", "name": "Item", "quantity": "Cant.", 
            "unit": "Unid.", "unit_cost": "Costo U.", "subtotal": "Subtotal"
        })
        st.dataframe(
            df_breakdown,
            column_config={
                "id": None,
                "Costo U.": st.column_config.NumberColumn(format="$%.2f"),
                "Subtotal": st.column_config.NumberColumn(format="$%.2f")
            },
            use_container_width=True,
            hide_index=True
        )
        
        total_recipe = sum(b["subtotal"] for b in breakdown)
        st.markdown(f"""
        <div style="text-align: right;">
            <p>Total Receta: <b>${total_recipe:.2f}</b></p>
            <p>Rendimiento: <b>{p_selected.yield_amount} {p_selected.yield_unit}</b></p>
            <p style="font-size: 1.2em; color: #ff4b4b;">Costo Final: <b>${service.get_product_cost(p_selected.id):.2f} / {p_selected.yield_unit}</b></p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("🛠️ Editar Componentes"):
            st.markdown("👉 **Eliminar Item**")
            item_to_remove_name = st.selectbox(
                "Seleccionar item para quitar", 
                [b["name"] for b in breakdown],
                key="edit_del_sel"
            )
            if st.button("Quitar de la Receta"):
                rid = next(b["id"] for b in breakdown if b["name"] == item_to_remove_name)
                service.remove_recipe_item(rid)
                st.rerun()
            
            st.divider()
            
            st.markdown("👉 **Agregar Nuevo Item**")
            e_c1, e_c2, e_c3 = st.columns([1, 2, 1])
            e_type = e_c1.radio("Tipo", ["Ingrediente", "Sub-Producto"], key="edit_add_type")
            
            if e_type == "Ingrediente":
                e_items = inventory_service.get_all_active_ingredients()
                e_options = {i.name: (i.id, i.unit) for i in e_items}
            else:
                e_items = service.get_all_active_products()
                e_options = {i.name: (i.id, i.yield_unit) for i in e_items if i.id != p_selected.id}

            if e_options:
                e_target = e_c2.selectbox("Recurso", list(e_options.keys()), key="edit_add_target")
                e_unit = e_options[e_target][1]
                e_qty_str = e_c3.text_input(f"Cant. ({e_unit})", value="1.0", key="edit_add_qty")
                
                if st.button("➕ Agregar a esta Receta"):
                    try:
                        q = float(e_qty_str.replace(",", "."))
                        target_id, _ = e_options[e_target]
                        if e_type == "Ingrediente":
                            service.add_recipe_item(p_selected.id, q, ingredient_id=target_id)
                        else:
                            service.add_recipe_item(p_selected.id, q, sub_product_id=target_id)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
    else:
        st.warning("Este producto no tiene ingredientes asignados.")
    
    if st.button("Cerrar", use_container_width=True):
        st.session_state.show_dialog_for = None
        st.rerun()

def render_products_module(session):
    st.header("🍕 Catálogo de Productos y Recetas")
    service = CatalogService(session)
    inventory_service = InventoryService(session)

    if "show_dialog_for" not in st.session_state:
        st.session_state.show_dialog_for = None

    # --- ÁREA DE CREACIÓN ---
    with st.expander("🛠️ Crear Nuevo Producto o Sub-receta"):
        if "draft_recipe" not in st.session_state:
            st.session_state.draft_recipe = []
        
        c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
        p_name = c1.text_input("Nombre (ej: Alfajor, Masa Base)", key="np_name")
        p_yield_str = c2.text_input("Rendimiento", value="1.0", key="np_yield")
        p_yield_unit = c3.selectbox("Unidad", ["unid.", "kg", "gr", "lt", "ml", "bandeja"], key="np_yield_unit")
        p_margin_str = c4.text_input("Margen Ganancia", value="1.0", key="np_margin")
        is_sub = st.checkbox("Es sub-receta (no se vende solo)", key="np_is_sub")

        st.divider()
        st.markdown("#### 🧂 Composición de la Receta")
        r_c1, r_c2, r_c3, r_c4 = st.columns([1, 2, 1, 1])
        res_type = r_c1.radio("Tipo", ["Ingrediente", "Sub-Producto"], horizontal=True, key="np_res_type")
        
        if res_type == "Ingrediente":
            items = inventory_service.get_all_active_ingredients()
            options = {i.name: (i.id, i.unit) for i in items}
        else:
            items = service.get_all_active_products()
            options = {i.name: (i.id, i.yield_unit) for i in items}

        target_name = r_c2.selectbox("Seleccionar Recurso", list(options.keys()) if options else ["Sin opciones"])
        selected_unit = options[target_name][1] if options and target_name != "Sin opciones" else ""
        qty_str = r_c3.text_input(f"Cantidad ({selected_unit})", value="1.0", key="np_qty_input")
        
        if r_c4.button("➕ Agregar a Lista", use_container_width=True):
            if options and target_name != "Sin opciones":
                try:
                    qty = float(qty_str.replace(",", "."))
                    target_id, unit = options[target_name]
                    st.session_state.draft_recipe.append({
                        "type": res_type, "id": target_id, "name": target_name, "unit": unit, "qty": qty
                    })
                    st.rerun()
                except ValueError: 
                    st.error("Cantidad inválida.")

        if st.session_state.draft_recipe:
            st.markdown("##### 📝 Lista de Items en Borrador")
            for idx, item in enumerate(st.session_state.draft_recipe):
                dc1, dc2, dc3, dc4, dc5 = st.columns([1, 2, 1, 1, 0.5])
                dc1.write(item["type"])
                dc2.write(item["name"])
                dc3.write(f"{item['qty']}")
                dc4.write(item["unit"])
                if dc5.button("❌", key=f"del_draft_{idx}"):
                    st.session_state.draft_recipe.pop(idx)
                    st.rerun()
            
            if st.button("🗑️ Limpiar Todo"):
                st.session_state.draft_recipe = []
                st.rerun()

        if st.button("💾 GUARDAR PRODUCTO COMPLETO", type="primary", use_container_width=True):
            if p_name and st.session_state.draft_recipe:
                try:
                    service.create_product_with_recipe(
                        p_name, float(p_yield_str.replace(",", ".")), p_yield_unit,
                        float(p_margin_str.replace(",", ".")), is_sub, st.session_state.draft_recipe
                    )
                    st.session_state.draft_recipe = []
                    st.success(f"Producto '{p_name}' creado.")
                    st.rerun()
                except Exception as e: 
                    st.error(f"Error: {e}")

    st.divider()

    # --- ÁREA DE GESTIÓN Y BÚSQUEDA ---
    st.subheader("📋 Explorador de Catálogo")
    search_query = st.text_input("🔍 Buscar por nombre...", placeholder="Escribe para filtrar y haz clic en 🔍 para ver el detalle...")

    all_prods = service.get_all_active_products()
    filtered_prods = all_prods
    if search_query:
        filtered_prods = [p for p in filtered_prods if search_query.lower() in p.name.lower()]
    
    final_prods = [p for p in filtered_prods if not p.is_intermediate]
    sub_prods = [p for p in filtered_prods if p.is_intermediate]

    def render_product_grid(title, prods_list):
        st.markdown(f"#### {title}")
        if prods_list:
            # Header
            h1, h2, h3, h4, h5 = st.columns([0.5, 3, 1.5, 1, 1.5])
            h1.write("**Acción**")
            h2.write("**Nombre**")
            h3.write("**Costo Unit.**")
            h4.write("**Unidad**")
            if "Venta" in title:
                h5.write("**Precio Sug.**")
            
            # Scrollable Container
            with st.container(height=350):
                for p in prods_list:
                    cost = service.get_product_cost(p.id)
                    row_c1, row_c2, row_c3, row_c4, row_c5 = st.columns([0.5, 3, 1.5, 1, 1.5])
                    
                    if row_c1.button("🔍", key=f"inspect_{p.id}"):
                        st.session_state.show_dialog_for = p.id
                        st.rerun()
                        
                    row_c2.write(p.name)
                    row_c3.write(f"${cost:.2f}")
                    row_c4.write(p.yield_unit)
                    
                    if "Venta" in title:
                        price = service.get_suggested_price(p.id)
                        row_c5.write(f"${price:.2f}")
        else:
            st.info(f"No hay {title.lower()} que coincidan.")

    render_product_grid("📦 Productos Finales (Venta)", final_prods)
    st.divider()
    render_product_grid("🧪 Sub-recetas (Intermedios)", sub_prods)

    # --- DISPARAR DIALOG ---
    if st.session_state.show_dialog_for:
        show_recipe_dialog(st.session_state.show_dialog_for, service, inventory_service)
