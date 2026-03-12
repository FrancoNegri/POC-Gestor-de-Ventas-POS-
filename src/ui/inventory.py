import streamlit as st
import pandas as pd
from src.services.inventory_service import InventoryService
from src.models import Ingredient
from src.ui.icons import Icons

def render_ingredient_detail_view(ingredient_id, session):
    """Full-page view to show and edit ingredient details."""
    service = InventoryService(session)
    ing = service.get_ingredient_by_id(ingredient_id)
    
    if not ing:
        st.error("Ingrediente no encontrado.")
        if st.button("Volver al Almacén", icon=":material/arrow_back:"):
            st.query_params.clear()
            st.rerun()
        return

    # Header with Navigation
    c_nav1, c_nav2 = st.columns([4, 1])
    if c_nav1.button("Volver al Almacén", icon=":material/arrow_back:"):
        del st.query_params["i_id"]
        st.rerun()
    
    if c_nav2.button("Eliminar", type="secondary", icon=":material/delete:", use_container_width=True):
        try:
            service.delete_ingredient(ing.id)
            del st.query_params["i_id"]
            st.rerun()
        except Exception as e:
            st.error(f"No se puede eliminar: {e}")

    st.markdown(f"### :{Icons.render(Icons.INVENTORY, 20)}: {ing.name}", unsafe_allow_html=True)
    st.markdown("---")

    col_edit, col_info = st.columns([2, 1])

    with col_edit:
        st.subheader("Editar Datos")
        with st.form("edit_ingredient_form"):
            new_name = st.text_input("Nombre", value=ing.name)
            new_cat = st.selectbox("Categoría", ["Lácteos", "Harinas", "Frutas", "Verduras", "Carnes", "Secos", "Otros"], 
                                 index=["Lácteos", "Harinas", "Frutas", "Verduras", "Carnes", "Secos", "Otros"].index(ing.category) if ing.category in ["Lácteos", "Harinas", "Frutas", "Verduras", "Carnes", "Secos", "Otros"] else 6)
            new_loc = st.text_input("Proveedor / Ubicación", value=ing.location if ing.location else "")
            
            st.markdown(f"##### {Icons.render(Icons.COSTS, 20)} Costeo Directo", unsafe_allow_html=True)
            st.info("Al actualizar el costo aquí, se impactará automáticamente en todas las recetas que usen este ingrediente.")
            new_unit = st.selectbox("Unidad", ["gr", "kg", "ml", "lt", "unid."], 
                                  index=["gr", "kg", "ml", "lt", "unid."].index(ing.unit) if ing.unit in ["gr", "kg", "ml", "lt", "unid."] else 0)
            new_cost = st.number_input("Costo por Unidad ($)", value=float(ing.cost), min_value=0.0, step=0.1)
            
            if st.form_submit_button("GUARDAR CAMBIOS", use_container_width=True, type="primary"):
                try:
                    service.update_ingredient(ing.id, name=new_name, unit=new_unit, cost=new_cost, category=new_cat, location=new_loc)
                    st.success("¡Ingrediente actualizado!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with col_info:
        st.subheader("Resumen")
        with st.container(border=True):
            st.write(f"**Costo actual:** ${ing.cost:.2f} / {ing.unit}")
            st.write(f"**Categoría:** {ing.category}")
            st.write(f"**Ubicación:** {ing.location if ing.location else 'N/A'}")
            
            # Placeholder for usage in recipes (could be improved later)
            st.divider()
            st.caption("Este costo se utiliza como base para el cálculo de Precios Sugeridos en el catálogo.")

def render_inventory_module(session):
    # Check if a specific ingredient is requested via URL
    if "i_id" in st.query_params:
        render_ingredient_detail_view(int(st.query_params["i_id"]), session)
        return

    st.markdown(f'<h3 style="display: flex; align-items: center;"> Inventario</h3>', unsafe_allow_html=True)
    service = InventoryService(session)

    # --- Formulario para Nuevo Ingrediente ---
    with st.expander("Agregar Nuevo Ingrediente", expanded=False, icon=":material/add_circle:"):
        with st.form("new_ingredient", clear_on_submit=True):
            c1, c2 = st.columns([2, 1])
            i_name = c1.text_input("Nombre (ej: Harina 0000)")
            i_cat = c2.selectbox("Categoría", ["Lácteos", "Harinas", "Frutas", "Verduras", "Carnes", "Secos", "Otros"])
            
            i_loc = st.text_input("Proveedor / Ubicación")
            
            st.markdown(f"##### {Icons.render(Icons.COSTS, 20)} Costeo", unsafe_allow_html=True)
            sc1, sc2, sc3 = st.columns(3)
            i_unit = sc1.selectbox("Unidad", ["gr", "kg", "ml", "lt", "unid."])
            # Use number_input to trigger numeric keypad on tablets
            t_price = sc2.number_input("Precio Total ($)", min_value=0.0, value=0.0, step=10.0)
            t_qty = sc3.number_input("Cantidad", min_value=0.1, value=1.0, step=1.0)
            
            if st.form_submit_button("GUARDAR INGREDIENTE", use_container_width=True):
                if i_name:
                    try:
                        service.create_ingredient(i_name, i_unit, t_price, t_qty, i_cat, i_loc)
                        st.success("¡Guardado!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:
                    st.warning("Nombre obligatorio.")

    # --- Filtro de Búsqueda ---
    search_query = st.text_input("Buscar ingrediente...", placeholder="Ej: Harina, Manteca...", key="ing_search", icon=":material/search:").strip().lower()

    # --- Tabla de Gestión Agrupada ---
    st.subheader("Inventario Actual")

    ings = service.get_all_active_ingredients()
    
    if ings:
        # Aplicar filtro si hay búsqueda
        if search_query:
            ings = [i for i in ings if search_query in i.name.lower()]

        if not ings:
            st.info(f"No se encontraron ingredientes que coincidan con '{search_query}'.")
            return

        # Lógica de Agrupación: Ubicación -> Categoría -> [Items]
        groups = {}
        for i in ings:
            loc = i.location.strip() if i.location and i.location.strip() else "General / Sin Ubicación"
            cat = i.category if i.category else "Otros"
            if loc not in groups:
                groups[loc] = {}
            if cat not in groups[loc]:
                groups[loc][cat] = []
            groups[loc][cat].append(i)

        # Ordenar ubicaciones para consistencia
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
                                    st.caption(f"**Costo:** ${i.cost:.2f} / {i.unit}")
                                if col_btn.button("Ver", key=f"inspect_ing_{i.id}", use_container_width=True, help=f"Ver detalle de {i.name}", icon=":material/visibility:"):
                                    st.query_params["i_id"] = i.id
                                    st.rerun()
    else:
        st.info("No hay ingredientes registrados.")
