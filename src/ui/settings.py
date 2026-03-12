import streamlit as st
from src.services.config_service import ConfigService

from src.ui.icons import Icons

def render_settings_module(session):
    """
    Renders the configuration panel for global system settings.
    Adheres to touch-first UI/UX mandates.
    """
    st.markdown(f'<h3 style="display: flex; align-items: center;"> Configuración</h3>', unsafe_allow_html=True)
    st.markdown("---")
    
    config_service = ConfigService(session)
    
    st.subheader("Descuento por Pago en Efectivo")
    st.info("Este valor se aplica automáticamente al cerrar una venta en efectivo.")
    
    current_discount = config_service.get_cash_discount()
    # Convert to percentage for easier UI editing (0.1 -> 10.0)
    current_percentage = current_discount * 100.0
    
    # Touch-first: Large numeric input
    new_percentage = st.number_input(
        "Porcentaje de Descuento (%)",
        min_value=0.0,
        max_value=100.0,
        value=current_percentage,
        step=1.0,
        help="Ej: 10 para un 10% de descuento."
    )
    
    # Touch-first: Large button with primary color
    if st.button("Guardar Cambios", use_container_width=True, type="primary"):
        # Convert back to decimal (10.0 -> 0.1)
        config_service.set_config("cash_discount", new_percentage / 100.0)
        st.success(f"Descuento actualizado a {new_percentage}%")
        # No st.rerun() needed for simple state update here, 
        # but could be added if other modules need immediate refresh.
