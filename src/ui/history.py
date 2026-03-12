import streamlit as st
import pandas as pd
from src.services.sales_service import SalesService
from src.ui.icons import Icons

def render_history_module(session):
    sales_service = SalesService(session)

    st.markdown(f'<h3 style="display: flex; align-items: center;">Reportes</h3>', unsafe_allow_html=True)
    st.caption("Consulta el historial de ventas y realiza cierres de caja.")

    # --- Obtener Datos ---
    sales = sales_service.get_sales_history()
    summary = sales_service.get_sales_summary()

    # --- Filtros y Resumen ---
    col_f1, col_f2 = st.columns([1.5, 2])
    
    with col_f1:
        search_query = st.text_input("Buscar en historial...", placeholder="Ej: Alfajor, Mesa #0, Efectivo...", key="hist_search", icon=":material/search:").strip().lower()

    with col_f2:
        # Mini cards for summary totals
        c1, c2, c3 = st.columns(3)
        with c1:
            with st.container(border=True):
                st.markdown(f"**Total**")
                st.markdown(f"### ${summary['total_revenue']:.0f}")
        with c2:
            with st.container(border=True):
                st.markdown(f"**Efectivo**")
                st.markdown(f"### :green[${summary['cash_total']:.0f}]")
        with c3:
            with st.container(border=True):
                st.markdown(f"**Digital**")
                st.markdown(f"### :blue[${summary['digital_total']:.0f}]")

    if not sales:
        st.info("No hay ventas registradas aún.")
        return

    # Convertir a DataFrame para facilitar manipulación y visualización
    data = []
    for s in sales:
        # Link orders names
        prod_list = [f"{o.snapshot_product_name or o.product.name} (x{o.quantity:g})" for o in s.items]
        
        data.append({
            "ID": s.id,
            "Fecha": s.sale_date.strftime("%Y-%m-%d %H:%M") if s.sale_date else "N/A",
            "Método": s.payment_method,
            "Productos": ", ".join(prod_list),
            "Desc. Extra": f"{s.extra_discount}%",
            "Total": s.total_amount
        })
    
    df = pd.DataFrame(data)

    # Filtrado Simple
    if search_query:
        mask = df.apply(lambda row: row.astype(str).str.contains(search_query, case=False).any(), axis=1)
        df = df[mask]

    # --- Acciones de Reporte ---
    c_act1, c_act2 = st.columns([1, 1])
    
    with c_act1:
        # Botón de Descarga (Nativo de Streamlit)
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="DESCARGAR EXCEL (CSV)",
            data=csv,
            file_name="historial_ventas.csv",
            mime="text/csv",
            use_container_width=True,
            icon=":material/download:"
        )

    # --- Tabla de Resultados ---
    st.divider()
    st.dataframe(df, use_container_width=True, hide_index=True)

    # --- Sección de Gestión (Anular) ---
    st.divider()
    with st.expander("Anular Ventas", expanded=False, icon=":material/delete_sweep:"):
        st.warning("La anulación de una venta es permanente y no devuelve el stock automáticamente en esta versión.")
        sale_id_to_del = st.number_input("ID de Venta a anular", min_value=1, step=1)
        if st.button("CONFIRMAR ANULACIÓN", type="secondary", use_container_width=True, icon=":material/warning:"):
            try:
                if sales_service.reopen_sale(sale_id_to_del):
                    st.success(f"Venta #{sale_id_to_del} anulada y órdenes reabiertas.")
                    st.rerun()
                else:
                    st.error(f"Venta #{sale_id_to_del} no encontrada.")
            except Exception as e:
                st.error(f"Error al anular: {e}")
