import streamlit as st

st.set_page_config(page_title="Test App")

st.title("Streamlit is Working!")
st.write("My first test application.")

name = st.text_input("Enter your name")

if name:
    st.success(f"Hello {name}!")