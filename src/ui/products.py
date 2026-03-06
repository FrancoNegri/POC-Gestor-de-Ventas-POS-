import streamlit as st
import pandas as pd
from src.services.catalog_service import CatalogService
from src.models import Product, Ingredient, Recipe

def render_products_module(session):
    st.header("🍕 Catálogo de Productos y Recetas")
    service = CatalogService(session)

    # --- Inicializar estado temporal de receta ---
    if "draft_recipe" not in st.session_state:
        st.session_state.draft_recipe = []

    # --- Sección 1: Crear Producto ---
    with st.container(border=True):
        st.markdown("### 🛠️ Configurar Nuevo Producto o Sub-receta")
        
        # 1.1 Datos Básicos (Fuera del form para interactividad con receta)
        c1, c2, c3 = st.columns([2, 1, 1])
        p_name = c1.text_input("Nombre (ej: Alfajor, Masa Base)", key="np_name")
        p_yield_str = c2.text_input("Rendimiento (unid.)", value="1.0", key="np_yield")
        p_margin_str = c3.text_input("Margen Ganancia", value="1.0", key="np_margin", help="1.0 = 100% de recargo sobre el costo")
        is_sub = st.checkbox("Es sub-receta (no se vende solo)", key="np_is_sub")

        st.divider()
        
        # 1.2 Armar Receta Temporal
        st.markdown("#### 🧂 Composición de la Receta")
        r_c1, r_c2, r_c3, r_c4 = st.columns([1, 2, 1, 1])
        
        res_type = r_c1.radio("Tipo", ["Ingrediente", "Sub-Producto"], horizontal=True, key="np_res_type")
        
        # Armar opciones limpias pero guardando la unidad en un dict auxiliar
        if res_type == "Ingrediente":
            items = session.query(Ingredient).filter_by(is_active=True).all()
            options = {i.name: (i.id, i.unit) for i in items}
        else:
            items = session.query(Product).filter_by(is_active=True).all()
            options = {i.name: (i.id, "unid.") for i in items}

        target_name = r_c2.selectbox("Seleccionar Recurso", list(options.keys()) if options else ["Sin opciones"])
        
        # Mostrar la unidad al lado del input de cantidad
        selected_unit = options[target_name][1] if options and target_name != "Sin opciones" else ""
        qty_str = r_c3.text_input(f"Cantidad ({selected_unit})", value="1.0", key="np_qty_input")
        
        if r_c4.button("➕ Agregar a Lista", use_container_width=True):
            if options and target_name != "Sin opciones":
                try:
                    qty = float(qty_str.replace(",", "."))
                    if qty > 0:
                        target_id, unit = options[target_name]
                        st.session_state.draft_recipe.append({
                            "type": res_type,
                            "id": target_id,
                            "name": target_name,
                            "unit": unit,
                            "qty": qty
                        })
                        st.rerun()
                    else:
                        st.error("La cantidad debe ser mayor a 0.")
                except ValueError:
                    st.error("Ingresa una cantidad válida.")

        # 1.3 Mostrar Receta Temporal
        if st.session_state.draft_recipe:
            draft_df = pd.DataFrame(st.session_state.draft_recipe)
            # Renombrar columnas para claridad visual
            draft_display = draft_df.rename(columns={"type": "Tipo", "name": "Nombre", "qty": "Cant.", "unit": "Unid."})
            st.table(draft_display[["Tipo", "Nombre", "Cant.", "Unid."]])
            if st.button("🗑️ Limpiar Receta", type="secondary"):
                st.session_state.draft_recipe = []
                st.rerun()

        st.divider()

        # 1.4 Botón Final de Guardado
        if st.button("💾 GUARDAR PRODUCTO COMPLETO", type="primary", use_container_width=True):
            if p_name and st.session_state.draft_recipe:
                try:
                    p_yield = float(p_yield_str.replace(",", "."))
                    p_margin = float(p_margin_str.replace(",", "."))
                    
                    # Crear Producto
                    new_p = Product(name=p_name, yield_amount=p_yield, profit_margin=p_margin, is_intermediate=is_sub)
                    session.add(new_p)
                    session.flush() # Para obtener el ID

                    # Crear Items de Receta
                    for item in st.session_state.draft_recipe:
                        if item["type"] == "Ingrediente":
                            ri = Recipe(product_id=new_p.id, ingredient_id=item["id"], quantity=item["qty"])
                        else:
                            ri = Recipe(product_id=new_p.id, sub_product_id=item["id"], quantity=item["qty"])
                        session.add(ri)
                    
                    session.commit()
                    st.session_state.draft_recipe = [] # Limpiar draft
                    st.success(f"Producto '{p_name}' creado con su receta.")
                    st.rerun()
                except Exception as e:
                    session.rollback()
                    st.error(f"Error al guardar: {e}")
            elif not p_name:
                st.warning("Falta el nombre del producto.")
            else:
                st.warning("La receta no puede estar vacía.")

    # --- Sección 2: Listado y Gestión de Existentes ---
    st.subheader("📋 Gestión de Productos Existentes")
    prods = session.query(Product).filter_by(is_active=True).all()
    
    for p in prods:
        with st.container(border=True):
            label = " [SUB-RECETA]" if p.is_intermediate else ""
            h_c1, h_c2, h_c3 = st.columns([3, 1.5, 1])
            h_c1.markdown(f"#### {p.name}{label}")
            
            with h_c2:
                cost = service.get_product_cost(p.id)
                price = service.get_suggested_price(p.id)
                st.write(f"Costo Unit: **${cost:.2f}**")
                if not p.is_intermediate:
                    st.write(f"Precio Sugerido: **${price:.2f}**")
            
            with h_c3:
                if st.button("🗑️ Borrar", key=f"btn_del_{p.id}", type="secondary", use_container_width=True):
                    p.is_active = False
                    session.commit()
                    st.rerun()

            # Ver Receta
            if p.recipe_items:
                with st.expander("Ver Receta Detallada"):
                    for item in p.recipe_items:
                        name = item.ingredient.name if item.ingredient_id else item.sub_product.name
                        unit = item.ingredient.unit if item.ingredient_id else "unid."
                        st.write(f"• {item.quantity} {unit} de {name}")
            else:
                st.warning("Sin receta.")
