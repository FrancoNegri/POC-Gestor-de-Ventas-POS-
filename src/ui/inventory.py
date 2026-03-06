import streamlit as st
import pandas as pd
from src.services.inventory_service import InventoryService
from src.models import Ingredient

def render_inventory_module(session):
    st.header("🧂 Almacén")
    service = InventoryService(session)

    # --- Formulario para Nuevo Ingrediente ---
    with st.expander("➕ Agregar Nuevo Ingrediente", expanded=False):
        with st.form("new_ingredient", clear_on_submit=True):
            c1, c2 = st.columns([2, 1])
            i_name = c1.text_input("Nombre (ej: Harina 0000)")
            i_cat = c2.selectbox("Categoría", ["Lácteos", "Harinas", "Frutas", "Verduras", "Carnes", "Secos", "Otros"])
            
            i_loc = st.text_input("Proveedor / Ubicación")
            
            st.markdown("##### 💰 Costeo")
            sc1, sc2, sc3 = st.columns(3)
            i_unit = sc1.selectbox("Unidad", ["gr", "kg", "ml", "lt", "unid."])
            total_price_str = sc2.text_input("Precio Total ($)", value="0.0")
            total_qty_str = sc3.text_input("Cantidad", value="1.0")
            
            if st.form_submit_button("GUARDAR INGREDIENTE", use_container_width=True):
                if i_name:
                    try:
                        t_price = float(total_price_str.replace(",", "."))
                        t_qty = float(total_qty_str.replace(",", "."))
                        service.create_ingredient(i_name, i_unit, t_price, t_qty, i_cat, i_loc)
                        st.success("¡Guardado!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
                else:
                    st.warning("Nombre obligatorio.")

    st.divider()

    # --- Tabla de Gestión Agrupada ---
    st.subheader("📋 Inventario Actual")
    ings = service.get_all_active_ingredients()
    
    if ings:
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
                st.markdown(f"### 📍 {loc}")
                
                cats = groups[loc]
                sorted_cats = sorted(cats.keys())
                
                for cat in sorted_cats:
                    with st.expander(f"📦 {cat} ({len(cats[cat])} items)", expanded=True):
                        # Header local
                        h1, h2, h3, h4 = st.columns([0.5, 3, 1.5, 1])
                        h1.write("**Acción**")
                        h2.write("**Nombre**")
                        h3.write("**Costo Unit.**")
                        h4.write("**Unidad**")
                        
                        for i in cats[cat]:
                            r1, r2, r3, r4 = st.columns([0.5, 3, 1.5, 1])
                            if r1.button("🗑️", key=f"del_ing_{i.id}", help=f"Eliminar {i.name}"):
                                try:
                                    service.delete_ingredient(i.id)
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error: {e}")
                            
                            r2.write(f"**{i.name}**")
                            r3.write(f"${i.cost:.2f}")
                            r4.write(i.unit)
    else:
        st.info("No hay ingredientes registrados.")
