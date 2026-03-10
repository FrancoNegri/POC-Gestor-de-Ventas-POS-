import streamlit as st
from src.models import init_db, Session
from src.ui.dashboard import render_dashboard_module
from src.ui.products import render_products_module
from src.ui.inventory import render_inventory_module
from src.ui.history import render_history_module
from src.ui.settings import render_settings_module

# Inicializar Base de Datos (crea tablas si no existen)
init_db()

st.set_page_config(
    page_title="Sales Manager - Panadería",
    page_icon="🥖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """
    Orquestador principal de la aplicación.
    Gestiona la navegación y la inyección de la sesión de base de datos.
    """
    st.sidebar.title("🥖 Sales Manager")
    st.sidebar.markdown("---")
    
    menu = {
        "Punto de Venta": "🖥️",
        "Productos y Recetas": "🍕",
        "Inventario de Materia Prima": "🧂",
        "Historial y Reportes": "📊",
        "Configuración": "⚙️"
    }
    
    choice = st.sidebar.radio(
        "Navegación", 
        list(menu.keys()),
        format_func=lambda x: f"{menu[x]} {x}"
    )

    # Inyección de Sesión de SQLAlchemy
    # Usamos context manager para asegurar el cierre de la sesión
    with Session() as session:
        try:
            if choice == "Punto de Venta":
                render_dashboard_module(session)
            elif choice == "Productos y Recetas":
                render_products_module(session)
            elif choice == "Inventario de Materia Prima":
                render_inventory_module(session)
            elif choice == "Historial y Reportes":
                render_history_module(session)
            elif choice == "Configuración":
                render_settings_module(session)
        except Exception as e:
            st.error(f"Ocurrió un error inesperado: {e}")
            session.rollback()

    st.sidebar.markdown("---")
    st.sidebar.caption("POC - Arquitectura en Capas v1.0")

if __name__ == "__main__":
    main()
