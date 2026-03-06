import streamlit as st
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService
from src.models import Product, Order

def render_dashboard_module(session):
    st.header("🖥️ Punto de Venta")
    sales_service = SalesService(session)
    catalog_service = CatalogService(session)

    # --- Sección 1: Carga de Pedidos ---
    with st.expander("➕ Cargar Nuevo Pedido", expanded=True):
        products = catalog_service.get_active_salable_products()
        
        if products:
            prod_options = {p.name: p.id for p in products}
            
            c1, c2 = st.columns([2, 1])
            selected_p_name = c1.selectbox("Producto", list(prod_options.keys()))
            table_num = c2.number_input("Mesa #", min_value=0, value=0, help="0 = Mostrador")
            
            c3, c4 = st.columns([1, 1])
            qty_str = c3.text_input("Cantidad", value="1")
            
            st.markdown("<br>", unsafe_allow_html=True) # Tablet spacing
            if c4.button("AGREGAR PEDIDO", use_container_width=True, type="primary"):
                try:
                    qty = int(qty_str)
                    if qty > 0:
                        sales_service.add_to_order(table_num, prod_options[selected_p_name], qty)
                        st.success("¡Agregado!")
                        st.rerun()
                    else:
                        st.error("Mínimo 1 unidad.")
                except ValueError:
                    st.error("Cantidad inválida.")
        else:
            st.warning("No hay productos disponibles para venta.")

    st.divider()

    # --- Sección 2: Cuentas Activas ---
    st.subheader("📋 Cuentas Activas")
    open_orders = sales_service.get_open_orders()
    
    if open_orders:
        tables = {}
        for o in open_orders:
            if o.table_number not in tables:
                tables[o.table_number] = []
            tables[o.table_number].append(o)
        
        t_keys = sorted(tables.keys())
        # Two columns for tablets is better than three to maintain button size
        cols = st.columns(2)
        
        for i, t_num in enumerate(t_keys):
            with cols[i % 2]:
                with st.container(border=True):
                    title = f"🪑 Mesa #{t_num}" if t_num > 0 else "🛍️ Mostrador"
                    st.markdown(f"#### {title}")
                    
                    total_mesa = 0
                    for o in tables[t_num]:
                        p_price = catalog_service.get_suggested_price(o.product_id)
                        subtotal = p_price * o.quantity
                        total_mesa += subtotal
                        
                        i_c1, i_c2 = st.columns([0.85, 0.15])
                        i_c1.write(f"{o.quantity}x {o.product.name} (**${subtotal:.2f}**)")
                        # Delete button with enough space
                        if i_c2.button("❌", key=f"del_o_{o.id}", use_container_width=True):
                            sales_service.remove_from_order(o.id)
                            st.rerun()
                    
                    st.divider()
                    st.markdown(f"**Total: :red[${total_mesa:.2f}]**")
                    
                    pm = st.selectbox("Pago", ["Efectivo", "Tarjeta", "Transferencia", "QR"], key=f"pm_{t_num}")
                    
                    if st.button(f"FINALIZAR COBRO", key=f"btn_pay_{t_num}", use_container_width=True, type="primary"):
                        try:
                            sales_service.close_sale(t_num, pm)
                            st.success("¡Vendido!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
    else:
        st.info("No hay pedidos pendientes.")
