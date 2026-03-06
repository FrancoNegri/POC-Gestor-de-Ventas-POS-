import streamlit as st
import pandas as pd
from src.services.inventory_service import InventoryService
from src.models import Ingredient

def render_inventory_module(session):
    st.header("🧂 Almacén de Materia Prima")
    service = InventoryService(session)

    # --- Formulario para Nuevo Ingrediente ---
    with st.container(border=True):
        st.markdown("### ➕ Agregar Nuevo Ingrediente")
        with st.form("new_ingredient", clear_on_submit=True):
            # Fila 1: Datos Básicos
            c1, c2, c3 = st.columns([2, 1, 1])
            i_name = c1.text_input("Nombre del Ingrediente (ej: Queso Crema)")
            i_cat = c2.selectbox("Categoría", ["Lácteos", "Harinas", "Frutas", "Verduras", "Carnes", "Secos", "Otros"])
            i_loc = c3.text_input("Ubicación / Proveedor (ej: Quesería Pepito)")
            
            # Fila 2: Unidad y Costeo Dinámico
            st.markdown("##### 💰 Costeo de Compra")
            sc1, sc2, sc3 = st.columns(3)
            i_unit = sc1.selectbox("Unidad de Medida", ["gr", "kg", "ml", "lt", "unidades"])
            total_price_str = sc2.text_input("Precio de Compra Total ($)", value="0.00")
            total_qty_str = sc3.text_input("Cantidad Comprada", value="1.00")
            
            st.info(f"El sistema calculará el costo por cada 1 {i_unit} automáticamente.")

            if st.form_submit_button("Guardar Ingrediente"):
                if i_name:
                    try:
                        # Parsing manual de los strings de entrada (para evitar el error de 0)
                        t_price = float(total_price_str.replace(",", "."))
                        t_qty = float(total_qty_str.replace(",", "."))
                        
                        # Usar el servicio para la lógica de negocio
                        service.create_ingredient(
                            name=i_name,
                            unit=i_unit,
                            total_price=t_price,
                            total_qty=t_qty,
                            category=i_cat,
                            location=i_loc
                        )
                        st.success(f"'{i_name}' guardado correctamente.")
                        st.rerun()
                    except ValueError as ve:
                        st.error(f"Error de validación: {ve}")
                    except Exception as e:
                        st.error(f"Error inesperado: {e}")
                else:
                    st.warning("El nombre es obligatorio.")

    # --- Tabla de Gestión ---
    st.subheader("📋 Inventario de Materia Prima")
    ings = session.query(Ingredient).filter_by(is_active=True).all()
    
    if ings:
        df_ings = pd.DataFrame([{
            "id": i.id,
            "Categoría": i.category,
            "Nombre": i.name,
            "Unidad": i.unit,
            "Costo Unitario": i.cost,
            "Ubicación": i.location
        } for i in ings])
        
        st.dataframe(
            df_ings,
            column_config={
                "id": None,
                "Costo Unitario": st.column_config.NumberColumn(format="$%.2f")
            },
            use_container_width=True,
            hide_index=True
        )
        
        # Opción de borrado rápido
        st.markdown("---")
        with st.expander("🛠️ Acciones"):
            to_delete = st.selectbox("Seleccionar ingrediente a eliminar", [i.name for i in ings])
            if st.button("Eliminar Ingrediente"):
                ing_to_del = session.query(Ingredient).filter_by(name=to_delete).first()
                service.delete_ingredient(ing_to_del.id)
                session.commit()
                st.rerun()
    else:
        st.info("No hay ingredientes registrados.")
