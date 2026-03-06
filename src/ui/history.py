import streamlit as st
import pandas as pd
import io
from datetime import datetime
from src.services.sales_service import SalesService
from src.models import Sale

def render_history_module(session):
    st.header("📊 Historial")
    sales_service = SalesService(session)

    # --- Métricas Generales ---
    sales = sales_service.get_sales_history()
    
    if sales:
        total_rec = sum(s.total_amount for s in sales)
        total_ganancia = 0
        for s in sales:
            for item in s.items:
                if item.snapshot_unit_price is not None:
                    ganancia_unit = item.snapshot_unit_price - item.snapshot_unit_cost
                    total_ganancia += (ganancia_unit * item.quantity)
        
        c1, c2 = st.columns(2)
        c1.metric("Recaudación", f"${total_rec:.2f}")
        c2.metric("Ganancia Est.", f"${total_ganancia:.2f}")
        st.metric("Ventas Totales", len(sales))

        st.divider()

        # --- Tabla Detallada ---
        st.subheader("📋 Detalle")
        full_data = []
        for s in sales:
            for item in s.items:
                full_data.append({
                    "Venta #": s.id,
                    "Fecha": s.sale_date.strftime('%d/%m %H:%M'),
                    "Producto": item.snapshot_product_name,
                    "Cant.": item.quantity,
                    "Precio U.": item.snapshot_unit_price,
                    "Subtotal": item.snapshot_unit_price * item.quantity,
                    "Pago": s.payment_method
                })
        
        df_full = pd.DataFrame(full_data)
        st.dataframe(df_full, use_container_width=True, hide_index=True)

        # Excel Export (Large button)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_full.to_excel(writer, index=False, sheet_name='Ventas')
        
        st.download_button(
            label="📥 DESCARGAR EXCEL",
            data=output.getvalue(),
            file_name=f"ventas_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            type="primary"
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # --- Gestión Individual de Ventas (Anulación) ---
        with st.expander("🛠️ Anular Ventas", expanded=False):
            sale_to_reopen = st.selectbox("Seleccionar Venta #", [s.id for s in sales])
            if st.button("ANULAR VENTA SELECCIONADA", type="secondary", use_container_width=True):
                if sales_service.reopen_sale(sale_to_reopen):
                    st.success("¡Venta anulada!")
                    st.rerun()
    else:
        st.info("No hay ventas registradas aún.")
