import streamlit as st
from lib.ui import inject_base, header

inject_base()
header("Help & Support", "Find answers or contact support.")
st.info("Need help? Check FAQs or reach out via the Billing Portal support link.")
