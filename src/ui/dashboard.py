import streamlit as st
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService
from src.models import Product, Order

def render_dashboard_module(session):
    st.header("🖥️ Tablero de Control de Ventas")
    sales_service = SalesService(session)
    catalog_service = CatalogService(session)

    # --- Sección 1: Carga de Pedidos ---
    with st.container(border=True):
        st.markdown("### ➕ Cargar Nuevo Pedido")
        # Solo productos finales (no sub-recetas) y activos
        products = session.query(Product).filter_by(is_active=True, is_intermediate=False).all()
        
        if products:
            prod_options = {p.name: p.id for p in products}
            
            c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
            selected_p_name = c1.selectbox("Producto", list(prod_options.keys()))
            qty_str = c2.text_input("Cant.", value="1")
            table_num = c3.number_input("Mesa #", min_value=0, value=0, help="0 = Mostrador")
            
            st.write("") # Padding
            if c4.button("Agregar", use_container_width=True):
                try:
                    qty = int(qty_str)
                    if qty > 0:
                        sales_service.add_to_order(table_num, prod_options[selected_p_name], qty)
                        st.success("Agregado!")
                        st.rerun()
                    else:
                        st.error("La cantidad debe ser mayor a 0.")
                except ValueError:
                    st.error("Ingresa un número entero válido.")
        else:
            st.warning("No hay productos disponibles para venta. Créalos en la sección de Productos.")

    st.divider()

    # --- Sección 2: Cuentas Activas ---
    st.subheader("📋 Cuentas Activas")
    open_orders = session.query(Order).filter_by(is_closed=0).all()
    
    if open_orders:
        # Agrupar por mesa
        tables = {}
        for o in open_orders:
            if o.table_number not in tables:
                tables[o.table_number] = []
            tables[o.table_number].append(o)
        
        # Renderizar Grilla de Mesas
        t_keys = sorted(tables.keys())
        cols = st.columns(3)
        
        for i, t_num in enumerate(t_keys):
            with cols[i % 3]:
                with st.container(border=True):
                    title = f"🪑 Mesa #{t_num}" if t_num > 0 else "🛍️ Mostrador"
                    st.markdown(f"#### {title}")
                    
                    total_mesa = 0
                    for o in tables[t_num]:
                        # El precio se calcula dinámicamente
                        p_price = catalog_service.get_suggested_price(o.product_id)
                        subtotal = p_price * o.quantity
                        total_mesa += subtotal
                        
                        i_c1, i_c2 = st.columns([0.8, 0.2])
                        i_c1.write(f"• {o.quantity}x {o.product.name}")
                        if i_c2.button("❌", key=f"del_o_{o.id}"):
                            sales_service.remove_from_order(o.id)
                            st.rerun()
                    
                    st.divider()
                    st.write(f"**Total actual: ${total_mesa:.2f}**")
                    
                    pm = st.selectbox("Método de Pago", ["Efectivo", "Tarjeta", "Transferencia", "QR"], key=f"pm_{t_num}")
                    
                    if st.button(f"Cobrar {title}", key=f"btn_pay_{t_num}", use_container_width=True, type="primary"):
                        try:
                            sales_service.close_sale(t_num, pm)
                            st.success("¡Venta exitosa!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
    else:
        st.info("No hay pedidos pendientes.")
