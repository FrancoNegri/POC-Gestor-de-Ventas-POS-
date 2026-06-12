import streamlit as st
import pandas as pd
from src.services.sales_service import SalesService
from src.ui.icons import Icons

def render_history_module(session):
    sales_service = SalesService(session)

    st.markdown(f'<h3 style="display: flex; align-items: center;">Reports</h3>', unsafe_allow_html=True)
    st.caption("Browse the sales history and run register closings.")

    # --- Fetch Data ---
    sales = sales_service.get_sales_history()
    summary = sales_service.get_sales_summary()

    # --- Filters and Summary ---
    col_f1, col_f2 = st.columns([1.5, 2])

    with col_f1:
        search_query = st.text_input("Search history...", placeholder="E.g.: Sandwich Cookie, Table #0, Cash...", key="hist_search", icon=":material/search:").strip().lower()

    with col_f2:
        # Mini cards for summary totals
        c1, c2, c3 = st.columns(3)
        with c1:
            with st.container(border=True):
                st.markdown(f"**Total**")
                st.markdown(f"### ${summary['total_revenue']:.0f}")
        with c2:
            with st.container(border=True):
                st.markdown(f"**Cash**")
                st.markdown(f"### :green[${summary['cash_total']:.0f}]")
        with c3:
            with st.container(border=True):
                st.markdown(f"**Digital**")
                st.markdown(f"### :blue[${summary['digital_total']:.0f}]")

    if not sales:
        st.info("No sales recorded yet.")
        return

    # Convert to DataFrame for easier manipulation and display
    data = []
    for s in sales:
        # Link orders names
        prod_list = [f"{o.snapshot_product_name or o.product.name} (x{o.quantity:g})" for o in s.items]

        data.append({
            "ID": s.id,
            "Date": s.sale_date.strftime("%Y-%m-%d %H:%M") if s.sale_date else "N/A",
            "Method": s.payment_method,
            "Products": ", ".join(prod_list),
            "Extra Disc.": f"{s.extra_discount}%",
            "Total": s.total_amount
        })

    df = pd.DataFrame(data)

    # Simple filtering
    if search_query:
        mask = df.apply(lambda row: row.astype(str).str.contains(search_query, case=False).any(), axis=1)
        df = df[mask]

    # --- Report Actions ---
    c_act1, c_act2 = st.columns([1, 1])

    with c_act1:
        # Download button (Streamlit native)
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="DOWNLOAD EXCEL (CSV)",
            data=csv,
            file_name="sales_history.csv",
            mime="text/csv",
            use_container_width=True,
            icon=":material/download:"
        )

    # --- Results Table ---
    st.divider()
    st.dataframe(df, use_container_width=True, hide_index=True)

    # --- Management Section (Void) ---
    st.divider()
    with st.expander("Void Sales", expanded=False, icon=":material/delete_sweep:"):
        st.warning("Voiding a sale is permanent and does not restore stock automatically in this version.")
        sale_id_to_del = st.number_input("Sale ID to void", min_value=1, step=1)
        if st.button("CONFIRM VOID", type="secondary", use_container_width=True, icon=":material/warning:"):
            try:
                if sales_service.reopen_sale(sale_id_to_del):
                    st.success(f"Sale #{sale_id_to_del} voided and orders reopened.")
                    st.rerun()
                else:
                    st.error(f"Sale #{sale_id_to_del} not found.")
            except Exception as e:
                st.error(f"Could not void sale: {e}")
