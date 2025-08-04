import streamlit as st
import time
import cv2
import numpy as np
import os
from PIL import Image
from database import init_db, add_user, verify_user, get_user_by_face, username_exists, face_exists
from face import register_face, compare_faces
from config import setup_logging
from descripteurs import glcm, lbp_feat, bitdesc_feat, concat, rechercheImages

setup_logging()
init_db()

st.set_page_config(page_title="Authentification + CBIR", layout="wide")

if 'logged_in' not in st.session_state:
    st.session_state.update({'logged_in': False, 'username': None, 'user_id': None})

def cbir_interface():
    st.title("Recherche d'images par contenu (CBIR)")
    img = st.file_uploader("Téléverser une image", type=["jpg", "png", "jpeg"])
    descripteur = st.selectbox("Choisissez le descripteur", ["GLCM", "LBP", "BiT", "Concat"])
    distance = st.selectbox("Distance de comparaison", ["euclidenne", "manhattan", "chebyshev", "canberra"])
    k = st.slider("Nombre d'images similaires à afficher", 1, 20, 5)
    dataset_dir = "data/"

    def extraire_vecteur(image_path, choix):
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError(f"Image illisible : {image_path}")
        if choix == "GLCM":
            return glcm(image_path)
        elif choix == "LBP":
            return lbp_feat(image_path)
        elif choix == "BiT":
            return bitdesc_feat(image_path)
        else:
            return concat(image_path)

    def construire_base_descripteurs(choix):
        base = []
        for racine, _, fichiers in os.walk(dataset_dir):
            for fichier in fichiers:
                chemin = os.path.join(racine, fichier)
                try:
                    img = cv2.imread(chemin, cv2.IMREAD_GRAYSCALE)
                    if img is not None:
                        vecteur = extraire_vecteur(chemin, choix)
                        base.append((chemin, vecteur, None))
                except Exception as e:
                    st.warning(f"Erreur sur {chemin} : {e}")
        return base

    if st.button("Rechercher") and img:
        image = Image.open(img).convert("L")
        img_np = np.array(image)
        chemin_temp = "temp_query.jpg"
        cv2.imwrite(chemin_temp, img_np)

        try:
            vecteur_requete = extraire_vecteur(chemin_temp, descripteur)
            st.image(image, caption="Image requête", width=200)

            base = construire_base_descripteurs(descripteur)
            st.write("Images dans la base :", len(base))

            resultats = rechercheImages(base, vecteur_requete, distance, k)

            if resultats:
                st.subheader("Résultats similaires :")

                # Grouper les résultats par catégorie (nom du sous-dossier)
                groupes = {}
                for chemin_complet, vecteur, dist in resultats:
                    categorie = os.path.basename(os.path.dirname(chemin_complet))
                    if categorie not in groupes:
                        groupes[categorie] = []
                    groupes[categorie].append((chemin_complet, dist))

                # Afficher chaque catégorie avec ses images
                for categorie, images in groupes.items():
                    st.markdown(f"### Catégorie : {categorie}")
                    colonnes = st.columns(5)
                    for i, (chemin, dist) in enumerate(images):
                        with colonnes[i % 5]:
                            if os.path.exists(chemin):
                                st.image(chemin, width=120, caption=f"{os.path.basename(chemin)}\n{dist:.3f}")
                            else:
                                st.warning(f"Image non trouvée : {chemin}")
            else:
                st.warning("Aucun résultat trouvé.")
        except Exception as e:
            st.error(f"Erreur : {e}")

def interface_connexion():
    st.title("Connexion ou Inscription")
    menu = st.radio("Choisissez une méthode", ["Connexion", "Inscription", "Authentification Faciale"])

    if menu == "Connexion":
        with st.form("login"):
            username = st.text_input("Nom d'utilisateur")
            password = st.text_input("Mot de passe", type="password")
            submit = st.form_submit_button("Se connecter")
            if submit:
                ok, user = verify_user(username, password)
                if ok:
                    st.session_state.update({'logged_in': True, 'username': username, 'user_id': user['id']})
                    st.success(f"Bienvenue {username}")
                    st.rerun()
                else:
                    st.error("Identifiants incorrects")

    elif menu == "Inscription":
        with st.form("register"):
            new_username = st.text_input("Nom d'utilisateur")
            email = st.text_input("Email")
            password = st.text_input("Mot de passe", type="password")
            confirm = st.text_input("Confirmer", type="password")
            face_image = st.camera_input("Prenez une photo pour le visage")
            submit = st.form_submit_button("S'inscrire")

            if submit:
                if not new_username or not email or not password:
                    st.error("Champs requis")
                elif password != confirm:
                    st.error("Les mots de passe ne correspondent pas")
                elif face_image is None:
                    st.error("Capture de visage requise")
                elif username_exists(new_username):
                    st.error("Nom déjà utilisé")
                elif face_exists(face_image.getvalue()):
                    st.error("Visage déjà enregistré")
                else:
                    if add_user(new_username, email, password, face_image.getvalue()):
                        st.success("Inscription réussie")
                        st.rerun()

    elif menu == "Authentification Faciale":
        face_image = st.camera_input("Authentifiez-vous par visage")
        if face_image:
            user = get_user_by_face(face_image.getvalue())
            if user:
                st.success(f"Bienvenue {user['username']}")
                st.session_state.update({'logged_in': True, 'username': user['username'], 'user_id': user['id']})
                st.rerun()
            else:
                st.error("Aucun visage correspondant trouvé.")

if st.session_state['logged_in']:
    cbir_interface()
else:
    interface_connexion()
