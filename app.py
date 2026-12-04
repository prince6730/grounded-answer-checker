from pathlib import Path

import streamlit as st
from grounded_checker import check

st.title("Grounded or Not")
st.write("Compare an AI answer with a reference policy.")

# Load the bundled policy by default, while keeping it editable in the app.
DEFAULT_REFERENCE = Path(__file__).with_name("reference.txt").read_text(encoding="utf-8")
reference = st.text_area("Reference document", value=DEFAULT_REFERENCE, height=220)
answer = st.text_area("AI answer", height=140)

if st.button("Check answer"):
    if not reference.strip() or not answer.strip():
        st.warning("Enter both the reference document and the AI answer.")
    else:
        for result in check(reference, answer):
            st.subheader(result.verdict.title())
            st.write(result.claim)
            st.caption(result.reason)
            if result.evidence:
                st.write("Reference:", result.evidence)
