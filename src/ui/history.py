import streamlit as st
import pandas as pd
import io
from datetime import datetime
from src.services.sales_service import SalesService
from src.models import Sale

def render_history_module(session):
    st.header("📊 Registro y Análisis de Ventas")
    sales_service = SalesService(session)

    # --- Métricas Generales ---
    sales = session.query(Sale).order_by(Sale.sale_date.desc()).all()
    
    if sales:
        total_rec = sum(s.total_amount for s in sales)
        # Ganancia total calculada de los snapshots
        total_ganancia = 0
        for s in sales:
            for item in s.items:
                if item.snapshot_unit_price is not None:
                    ganancia_unit = item.snapshot_unit_price - item.snapshot_unit_cost
                    total_ganancia += (ganancia_unit * item.quantity)
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Recaudación Total", f"${total_rec:.2f}")
        c2.metric("Ganancia Est. Total", f"${total_ganancia:.2f}")
        c3.metric("Ventas Totales", len(sales))

        st.divider()

        # --- Tabla Detallada (Usando Snapshots) ---
        st.subheader("📋 Detalle de Operaciones")
        full_data = []
        for s in sales:
            for item in s.items:
                full_data.append({
                    "Venta #": s.id,
                    "Fecha": s.sale_date.strftime('%Y-%m-%d %H:%M'),
                    "Producto": item.snapshot_product_name,
                    "Cant.": item.quantity,
                    "Precio Unit.": item.snapshot_unit_price,
                    "Costo Unit.": item.snapshot_unit_cost,
                    "Subtotal": item.snapshot_unit_price * item.quantity,
                    "Ganancia": (item.snapshot_unit_price - item.snapshot_unit_cost) * item.quantity,
                    "Pago": s.payment_method
                })
        
        df_full = pd.DataFrame(full_data)
        st.dataframe(df_full, use_container_width=True, hide_index=True)

        # Excel Export
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_full.to_excel(writer, index=False, sheet_name='Ventas')
        
        st.download_button(
            label="📥 Descargar Reporte Completo (Excel)",
            data=output.getvalue(),
            file_name=f"historial_ventas_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

        # --- Gestión Individual de Ventas (Anulación) ---
        with st.expander("🛠️ Gestión Avanzada de Ventas"):
            st.warning("Desde aquí puedes anular ventas cerradas para corregir errores.")
            sale_to_reopen = st.selectbox("Seleccionar Venta a Anular", [s.id for s in sales])
            if st.button("Reabrir Mesa (Anular Venta)", type="secondary"):
                if sales_service.reopen_sale(sale_to_reopen):
                    st.success(f"Venta #{sale_to_reopen} anulada y pedidos devueltos a la mesa.")
                    st.rerun()
                else:
                    st.error("No se pudo reabrir la venta.")

    else:
        st.info("No hay ventas registradas aún.")
