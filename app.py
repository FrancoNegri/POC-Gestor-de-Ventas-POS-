import streamlit as st
import pandas as pd
from database import Session, Ingredient, Product, Recipe, Order, Sale, init_db
from sqlalchemy.orm import joinedload
from datetime import datetime

# Initialize the database
init_db()

st.set_page_config(page_title="Gestor de Ventas POC", layout="wide")

def main():
    """
    Función principal de la aplicación.
    Gestiona la navegación lateral y renderiza los diferentes módulos:
    - Punto de Venta (Tablero de Control)
    - Gestión de Productos y Recetas
    - Ingredientes y Costos (Inventario base)
    - Historial de Ventas con desglose
    """
    st.title("Sistema Gestor de Ventas y Recetas")
    
    # Sidebar navigation
    menu = ["Punto de Venta", "Productos y Recetas", "Ingredientes y Costos", "Historial de Ventas"]
    choice = st.sidebar.selectbox("Menú Principal", menu)

    session = Session()

    if choice == "Punto de Venta":
        st.header("🖥️ Tablero de Control de Ventas")
        
        # --- SECCION 1: CARGA DE PEDIDOS (FIJA) ---
        with st.container(border=True):
            st.markdown("### ➕ Cargar Nuevo Pedido")
            products = session.query(Product).all()
            product_names = [p.name for p in products]
            
            c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
            with c1:
                selected_product = st.selectbox("Producto", product_names if product_names else ["No hay productos"])
            with c2:
                quantity = st.number_input("Cant.", min_value=1, value=1)
            with c3:
                table_number = st.number_input("Mesa #", min_value=0, value=0, help="0 para Mostrador")
            with c4:
                st.write("") # Spacer for vertical alignment
                st.write("") 
                if st.button("Agregar", use_container_width=True):
                    if product_names:
                        prod = session.query(Product).filter_by(name=selected_product).first()
                        new_order = Order(table_number=table_number, product_id=prod.id, quantity=quantity)
                        session.add(new_order)
                        session.commit()
                        st.success(f"Ok!")
                        st.rerun()

        st.divider()

        # --- SECCION 2: CUENTAS ABIERTAS ---
        st.subheader("📋 Cuentas Activas")
        open_orders = session.query(Order).filter(Order.is_closed == 0).all()
        
        if open_orders:
            # Group by table
            tables = {}
            for order in open_orders:
                if order.table_number not in tables:
                    tables[order.table_number] = []
                tables[order.table_number].append(order)
            
            # Display tables in a grid
            table_keys = sorted(tables.keys())
            cols = st.columns(3) # 3 columns for table cards
            
            for i, t_num in enumerate(table_keys):
                with cols[i % 3]:
                    with st.container(border=True):
                        title = f"🪑 Mesa #{t_num}" if t_num > 0 else "🛍️ Venta Rápida"
                        st.markdown(f"### {title}")
                        
                        total_mesa = 0
                        items_summary = ""
                        for o in tables[t_num]:
                            prod = session.query(Product).get(o.product_id)
                            sub = prod.price * o.quantity
                            total_mesa += sub
                            st.write(f"• {o.quantity}x {prod.name} (${sub:.2f})")
                        
                        st.write(f"**Total: ${total_mesa:.2f}**")
                        
                        pm = st.selectbox("Pago", ["Efectivo", "Tarjeta", "Transf.", "QR"], key=f"pm_{t_num}")
                        
                        if st.button(f"Cobrar {title}", key=f"btn_{t_num}", use_container_width=True):
                            new_sale = Sale(total_amount=total_mesa, payment_method=pm)
                            session.add(new_sale)
                            session.flush()
                            for o in tables[t_num]:
                                o.is_closed = 1
                                o.sale_id = new_sale.id
                            session.commit()
                            st.success("Cobrado!")
                            st.rerun()
        else:
            st.info("No hay pedidos pendientes.")

    elif choice == "Productos y Recetas":
        st.header("🍕 Gestión de Productos")
        
        with st.expander("Crear Nuevo Producto"):
            with st.form("new_product"):
                p_name = st.text_input("Nombre del Producto")
                p_price = st.number_input("Precio de Venta", min_value=0.0, format="%.2f")
                submitted = st.form_submit_button("Guardar Producto")
                if submitted and p_name:
                    new_p = Product(name=p_name, price=p_price)
                    session.add(new_p)
                    session.commit()
                    st.success(f"Producto {p_name} creado.")
                    st.rerun()

        st.subheader("Lista de Productos y sus Recetas")
        prods = session.query(Product).all()
        for p in prods:
            col_a, col_b = st.columns([3, 1])
            col_a.markdown(f"**{p.name}** - Precio: ${p.price:.2f}")
            
            # Show recipe for this product
            recipe_items = session.query(Recipe).filter_by(product_id=p.id).all()
            total_cost = 0
            if recipe_items:
                for item in recipe_items:
                    ing = session.query(Ingredient).get(item.ingredient_id)
                    cost_item = ing.cost * item.quantity
                    total_cost += cost_item
                    col_a.write(f"  - {item.quantity} {ing.unit} de {ing.name} (Costo: ${cost_item:.2f})")
                col_a.write(f"  *Costo Total Receta: ${total_cost:.2f}* | *Margen: ${(p.price - total_cost):.2f}*")
            else:
                col_a.warning("Sin receta cargada.")

            with col_b:
                if st.button("Agregar Ingrediente", key=f"add_ing_{p.id}"):
                    st.session_state[f"show_add_recipe_{p.id}"] = True
            
            if st.session_state.get(f"show_add_recipe_{p.id}", False):
                all_ingredients = session.query(Ingredient).all()
                if all_ingredients:
                    ing_names = {i.name: i.id for i in all_ingredients}
                    with st.form(f"form_recipe_{p.id}"):
                        sel_ing = st.selectbox("Ingrediente", list(ing_names.keys()))
                        qty_ing = st.number_input("Cantidad", min_value=0.01)
                        if st.form_submit_button("Vincular"):
                            new_recipe_item = Recipe(product_id=p.id, ingredient_id=ing_names[sel_ing], quantity=qty_ing)
                            session.add(new_recipe_item)
                            session.commit()
                            st.session_state[f"show_add_recipe_{p.id}"] = False
                            st.rerun()
                else:
                    st.error("Carga ingredientes primero en la otra sección.")

    elif choice == "Ingredientes y Costos":
        st.header("🧂 Almacén de Ingredientes")
        
        with st.form("new_ingredient"):
            i_name = st.text_input("Nombre del Ingrediente")
            i_unit = st.selectbox("Unidad", ["gr", "kg", "ml", "lt", "unidades"])
            i_cost = st.number_input("Costo por Unidad", min_value=0.0, format="%.2f")
            if st.form_submit_button("Agregar Ingrediente"):
                if i_name:
                    new_i = Ingredient(name=i_name, unit=i_unit, cost=i_cost)
                    session.add(new_i)
                    session.commit()
                    st.success(f"Ingrediente {i_name} agregado.")
                    st.rerun()

        st.subheader("Inventario de Costos")
        ings = session.query(Ingredient).all()
        if ings:
            df_ings = pd.DataFrame([{
                "Nombre": i.name,
                "Unidad": i.unit,
                "Costo Unitario": f"${i.cost:.2f}"
            } for i in ings])
            st.table(df_ings)

    elif choice == "Historial de Ventas":
        st.header("📊 Registro de Ventas")
        sales = session.query(Sale).order_by(Sale.sale_date.desc()).all()
        if sales:
            total_hist = sum(s.total_amount for s in sales)
            st.metric("Recaudación Total", f"${total_hist:.2f}")
            
            for s in sales:
                with st.expander(f"Venta #{s.id} - {s.sale_date.strftime('%d/%m %H:%M')} - ${s.total_amount:.2f}"):
                    st.write(f"**Método de Pago:** {s.payment_method}")
                    st.write("**Productos:**")
                    items_data = []
                    for item in s.items:
                        prod = session.query(Product).get(item.product_id)
                        items_data.append({
                            "Producto": prod.name,
                            "Cantidad": item.quantity,
                            "Precio Unit.": f"${prod.price:.2f}",
                            "Subtotal": f"${(prod.price * item.quantity):.2f}"
                        })
                    st.table(pd.DataFrame(items_data))
        else:
            st.info("Aún no se han registrado ventas.")

    session.close()

if __name__ == "__main__":
    main()
