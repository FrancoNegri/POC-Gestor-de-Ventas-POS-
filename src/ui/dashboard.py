import streamlit as st
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService
from src.services.config_service import ConfigService
from src.models import Product, Order
from src.ui.icons import Icons

def render_dashboard_module(session):
    st.markdown(f"### Ventas", unsafe_allow_html=True)
    sales_service = SalesService(session)
    catalog_service = CatalogService(session)

    # --- Sección 1: Carga de Pedidos ---
    with st.expander("Cargar Nuevo Pedido", expanded=True, icon=":material/add_shopping_cart:"):
        products = catalog_service.get_active_salable_products()
        
        if products:
            # Map name to Product object for easier access to unit and ID
            prod_map = {p.name: p for p in products}
            
            c1, c2 = st.columns([2, 1])
            selected_p_name = c1.selectbox("Producto", list(prod_map.keys()))
            table_num = c2.number_input("Mesa #", min_value=0, value=0, help="0 = Mostrador")
            
            selected_product = prod_map[selected_p_name]
            
            c3, c4 = st.columns([1, 1])
            # Handle KG to GR conversion in the UI
            is_kg = selected_product.yield_unit == "kg"
            display_unit = "gr" if is_kg else selected_product.yield_unit
            
            # For non-KG products (e.g. unid.), force integer input (value=1, step=1)
            # For KG products, allow decimals if needed (value=1.0, step=1.0)
            if is_kg:
                qty = c3.number_input(f"Cantidad ({display_unit})", min_value=1.0, value=1.0, step=1.0)
            else:
                qty = c3.number_input(f"Cantidad ({display_unit})", min_value=1, value=1, step=1)
            
            st.markdown("<br>", unsafe_allow_html=True) # Tablet spacing
            if c4.button("AGREGAR PEDIDO", use_container_width=True, type="primary", icon=":material/add:"):
                if qty > 0:
                    # Convert to kg if base unit is kg
                    db_qty = qty / 1000.0 if is_kg else float(qty)
                    sales_service.add_to_order(table_num, selected_product.id, db_qty)
                    st.success(f"¡{selected_product.name} agregado!")
                    st.rerun()
                else:
                    st.error("Mínimo 1 unidad.")
        else:
            st.warning("No hay productos disponibles para venta.")

    st.divider()

    # --- Sección 2: Cuentas Activas ---
    st.subheader("Cuentas Activas")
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
                    title = f"Mesa #{t_num}" if t_num > 0 else "Mostrador"
                    icon_name = ":material/table_restaurant:" if t_num > 0 else ":material/storefront:"
                    st.markdown(f"#### {icon_name} {title}")
                    
                    total_mesa = 0
                    for o in tables[t_num]:
                        p_price = catalog_service.get_suggested_price(o.product_id)
                        subtotal = p_price * o.quantity
                        total_mesa += subtotal
                        
                        # Extra container for item card styling
                        with st.container(border=True):
                            i_c1, i_c2 = st.columns([0.80, 0.20])
                            
                            # Display conversion for KG products
                            if o.product.yield_unit == "kg":
                                display_qty = o.quantity * 1000.0
                                display_unit = "gr"
                            else:
                                display_qty = o.quantity
                                display_unit = o.product.yield_unit
                            
                            i_c1.write(f"{display_qty:g} {display_unit} x {o.product.name} (**${subtotal:.2f}**)")
                            # Delete button with enough space
                            if i_c2.button("❌", key=f"del_o_{o.id}", use_container_width=True, help="Eliminar ítem"):
                                sales_service.remove_from_order(o.id)
                                st.rerun()
                    
                    st.divider()
                    config_service = ConfigService(session)
                    cash_discount = config_service.get_cash_discount()
                    
                    c_pay1, c_pay2 = st.columns(2)
                    pm = c_pay1.selectbox("Método de Pago", ["Efectivo", "Tarjeta", "Transferencia", "QR"], key=f"pm_{t_num}")
                    extra_desc = c_pay2.number_input("Desc. Extra (%)", min_value=0, max_value=100, value=0, step=1, key=f"ed_{t_num}")
                    
                    # Total discount calculation (UI only for preview)
                    applied_cash_discount = cash_discount if pm == "Efectivo" else 0.0
                    total_discount_factor = applied_cash_discount + (extra_desc / 100.0)
                    final_total = total_mesa * (1 - total_discount_factor)

                    st.markdown(f"**Subtotal:** :gray[${total_mesa:.2f}]")
                    if total_discount_factor > 0:
                        st.markdown(f"**Descuento Total ({total_discount_factor*100:g}%):** :green[-${total_mesa * total_discount_factor:.2f}]")
                    
                    st.markdown(f"### :red[Total: ${final_total:.2f}]")
                    
                    if st.button(f"FINALIZAR Y COBRAR", key=f"btn_pay_{t_num}", use_container_width=True, type="primary", icon=":material/payments:"):
                        try:
                            sales_service.close_sale(t_num, pm, extra_discount_pct=extra_desc)
                            st.success("¡Vendido!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
    else:
        st.info("No hay pedidos pendientes.")
