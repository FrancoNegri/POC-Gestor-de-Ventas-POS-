import streamlit as st
from src.ui.icons import Icons
from src.data import init_backend, get_session_context
from src.ui.dashboard import render_dashboard_module
from src.ui.products import render_products_module
from src.ui.inventory import render_inventory_module
from src.ui.history import render_history_module
from src.ui.settings import render_settings_module

# Inicializar backend de almacenamiento
init_backend()

st.set_page_config(
    page_title="Sales Manager - Panadería",
    page_icon=Icons.to_data_uri(Icons.BAKERY),
    layout="wide",
    initial_sidebar_state="expanded"
)

# Global CSS for "Cookie" styled cards and touch-first responsiveness
st.markdown("""
<style>
    /* Fade-in animation for page transitions - targeted to main containers */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    /* Target multiple possible main container classes for robustness */
    .stMainBlockContainer, [data-testid="stAppViewBlockContainer"] {
        animation: fadeIn 0.5s cubic-bezier(0.16, 1, 0.3, 1);
    }

    /* Styled container for cards (using st.container(border=True)) */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FDF5E6; /* OldLace / Cookie background */
        border-radius: 12px !important;
        border: 1px solid #E6D5B8 !important;
        margin-bottom: 8px !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    /* Improved hover for cards - more pronounced shadow and lift */
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(210, 105, 30, 0.15); /* Warm colored shadow */
        border-color: #d2691e !important;
        background-color: #ffffff !important; /* Slightly brighter on hover */
    }
    [data-testid="stVerticalBlockBorderWrapper"]:active {
        transform: scale(0.97);
    }

    /* Interactive Dropdown (selectbox) styling */
    /* Target the container and the control div */
    div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div {
        transition: all 0.3s ease !important;
        border-radius: 8px !important;
    }
    div[data-testid="stSelectbox"] > div[data-baseweb="select"] > div:hover {
        border-color: #5D9CEC !important;
        background-color: #f8fbff !important;
    }
    div[data-testid="stSelectbox"] > div[data-baseweb="select"]:focus-within > div {
        box-shadow: 0 0 0 3px rgba(93, 156, 236, 0.2) !important;
        border-color: #5D9CEC !important;
    }

    /* Larger touch targets and animations for buttons */
    .stButton > button {
        height: 48px !important;
        border-radius: 8px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 15px rgba(0,0,0,0.1);
        filter: brightness(1.05);
    }
    .stButton > button:active {
        transform: translateY(-1px) scale(0.96);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    /* Subtle pulsing for focus states */
    @keyframes pulse-focus {
        0% { box-shadow: 0 0 0 0 rgba(93, 156, 236, 0.4); }
        70% { box-shadow: 0 0 0 6px rgba(93, 156, 236, 0); }
        100% { box-shadow: 0 0 0 0 rgba(93, 156, 236, 0); }
    }
    .stButton > button:focus:not(:active) {
        animation: pulse-focus 1.5s infinite;
    }
    
    /* Pastel colors for Sidebar Navigation Icons */
    /* Target all descendants of each radio option for maximum compatibility */
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(1) * {
        color: #5D9CEC !important; /* Pastel Blue (POS) */
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(2) * {
        color: #48CFAD !important; /* Pastel Teal (Productos) */
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(3) * {
        color: #FFCE54 !important; /* Pastel Yellow (Recetas) */
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(4) * {
        color: #AC92EC !important; /* Pastel Violet (Inventario) */
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(5) * {
        color: #d2691e !important; /* Pastel Red (Reportes) */
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] > label:nth-of-type(6) * {
        color: #AAB2BD !important; /* Pastel Grey (Configuración) */
        font-weight: 500 !important;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """
    Orquestador principal de la aplicación.
    Gestiona la navegación y la inyección de la sesión de base de datos.
    """
    st.sidebar.markdown(f'## {Icons.render(Icons.BAKERY, 32)} Sales Manager', unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    menu = {
        "POS": ":material/point_of_sale: Ventas",
        "Productos": ":material/bakery_dining: Productos",
        "Recetas": ":material/receipt_long: Recetas",
        "Inventario": ":material/inventory_2: Inventario",
        "Reportes": ":material/assessment: Reportes",
        "Configuración": ":material/settings: Configuración"
    }
    
    # Mapping for URL persistence
    menu_to_page = {
        "POS": "pos",
        "Productos": "products",
        "Recetas": "recipes",
        "Inventario": "inventory",
        "Reportes": "history",
        "Configuración": "settings"
    }
    page_to_menu = {v: k for k, v in menu_to_page.items()}
    
    menu_items = list(menu.keys())
    
    # 1. Determine current module from URL or default
    current_page = st.query_params.get("page", "pos")
    
    # 2. Priority override: if p_id or i_id exists, force that module
    if "p_id" in st.query_params:
        # We need to decide if p_id belongs to products or recipes. 
        # For simplicity, if we don't know, we could default to products,
        # but the CatalogService could tell us. 
        # However, to keep it simple and responsive, we'll use the existing current_page 
        # if it's already products or recipes.
        if current_page not in ["products", "recipes"]:
            current_page = "products"
    elif "i_id" in st.query_params:
        current_page = "inventory"
        
    # 3. Calculate index for the sidebar radio
    default_index = 0
    try:
        target_menu_name = page_to_menu.get(current_page, "POS")
        default_index = menu_items.index(target_menu_name)
    except ValueError:
        default_index = 0

    def update_url():
        # This triggers when the sidebar is clicked
        new_choice = st.session_state.nav_choice
        st.query_params["page"] = menu_to_page[new_choice]
        # When changing main module, clear any detail IDs
        if "p_id" in st.query_params: del st.query_params["p_id"]
        if "i_id" in st.query_params: del st.query_params["i_id"]

    choice = st.sidebar.radio(
        "Navegación", 
        menu_items,
        index=default_index,
        format_func=lambda x: menu[x],
        key="nav_choice",
        on_change=update_url
    )

    # Ensure the URL reflects the initial or forced state if it's missing
    if "page" not in st.query_params:
        st.query_params["page"] = menu_to_page[choice]

    # Inyección de Sesión de SQLAlchemy
    # Usamos context manager para asegurar el cierre de la sesión
    with get_session_context() as session:
        try:
            if choice == "POS":
                render_dashboard_module(session)
            elif choice == "Productos":
                render_products_module(session, only_intermediate=False)
            elif choice == "Recetas":
                render_products_module(session, only_intermediate=True)
            elif choice == "Inventario":
                render_inventory_module(session)
            elif choice == "Reportes":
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
