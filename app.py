import streamlit as st

st.title("Pozdrav iz Python web appa 👋")
ime = st.text_input("Kako se zoveš?")
if ime:
    st.success(f"Hej {ime}, dobrodošao na moju web aplikaciju!")

broj = st.slider("Odaberi broj", 1, 10, 5)
st.write(f"Tvoj broj + 10 = {broj + 10}")
