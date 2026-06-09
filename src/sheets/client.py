import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


@st.cache_resource
def get_gspread_client():
    sa = st.secrets["gcp_service_account"]
    # Build dict via explicit key access — st.secrets AttrDict drops keys with dict()
    creds_dict = {
        "type": sa["type"],
        "project_id": sa["project_id"],
        "private_key_id": sa["private_key_id"],
        "private_key": sa["private_key"].replace("\\n", "\n"),
        "client_email": sa["client_email"],
        "client_id": sa["client_id"],
        "auth_uri": sa["auth_uri"],
        "token_uri": sa["token_uri"],
        "auth_provider_x509_cert_url": sa["auth_provider_x509_cert_url"],
        "client_x509_cert_url": sa["client_x509_cert_url"],
        "universe_domain": "googleapis.com",
    }
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    return gspread.authorize(creds)
