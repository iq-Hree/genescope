"""GeneScope: start the app with `streamlit run app.py`."""

import streamlit as st

from modules.config import APP_NAME, APP_SUBTITLE
from modules.ui import ASSETS, load_css

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_SUBTITLE}",
    page_icon=str(ASSETS / "icon.svg"),
    layout="wide",
)
load_css()
st.logo(str(ASSETS / "logo.svg"), size="large")

page = st.navigation(
    [
        st.Page("views/home.py", title="Home", default=True),
        st.Page("views/analyse.py", title="Analyse"),
        st.Page("views/methods.py", title="Methods"),
    ],
    position="top",
)
page.run()
