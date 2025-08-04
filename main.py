import streamlit as st

st.set_page_config(page_title="CBIR Auth", layout="centered")

def main():
    st.title("Application CBIR avec Authentification")
    st.write("""
    Cette application permet la recherche d'images similaires à partir de leurs descripteurs visuels.
    Authentification sécurisée + descripteurs GLCM, Haralick, BiT, Concat.
    """)

    if st.button("Commencer"):
        st.switch_page("app.py")

if __name__ == "__main__":
    main()
