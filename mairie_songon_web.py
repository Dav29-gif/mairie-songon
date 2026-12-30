import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

st.set_page_config(page_title="Mairie de Songon", page_icon="🏛️", layout="wide")

# Connexion à Firebase Cloud Firestore
if not firebase_admin._apps:
    cred = credentials.Certificate(dict(st.secrets["firebase"]))
    firebase_admin.initialize_app(cred)

db = firestore.client()
DOC_REF = db.collection("mairie_songon").document("employes_data")

def charger_employes():
    doc = DOC_REF.get()
    if doc.exists:
        return doc.to_dict().get("liste", [])
    return []

def sauvegarder_employes(liste):
    DOC_REF.set({"liste": liste})

st.markdown("""
<style>
    .stButton>button {
        background-color: #1e3a5f;
        color: white;
        border-radius: 8px;
        border: none;
    }
    .stButton>button:hover {
        background-color: #2c5282;
        color: white;
    }
    .title-box {
        background: linear-gradient(90deg, #1e3a5f, #2c5282);
        padding: 20px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 25px;
    }
    .employee-card {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        margin-bottom: 12px;
        color: #1a1a1a;
    }
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "employes" not in st.session_state:
    st.session_state.employes = charger_employes()

# ========== CONNEXION ==========
if not st.session_state.logged_in:
    st.markdown("""
    <div class="title-box">
        <h1>🏛️ Mairie de Songon</h1>
        <p>Système de gestion des employés</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.subheader("🔐 Connexion")
        username = st.text_input("Identifiant")
        password = st.text_input("Mot de passe", type="password")

        if st.button("Se connecter", use_container_width=True):
            if username.strip() == "admin" and password.strip() == "songon2026":
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Identifiant ou mot de passe incorrect")


# ========== APPLICATION ==========
else:
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown("""
        <div class="title-box">
            <h2>🏛️ Mairie de Songon — Gestion des employés</h2>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.write("")
        st.write("")
        if st.button("🚪 Déconnexion"):
            st.session_state.logged_in = False
            st.rerun()

    menu = st.sidebar.radio(
        "Menu",
        ["🏠 Accueil", "➕ Ajouter un employé", "📋 Voir / Modifier / Supprimer", "🔍 Rechercher"]
    )

    st.sidebar.markdown("---")
    st.sidebar.write("👤 Connecté en tant que **admin**")
    st.sidebar.write(f"📊 {len(st.session_state.employes)} employé(s) enregistré(s)")

    if menu == "🏠 Accueil":
        st.header("Bienvenue")
        st.write("Utilisez le menu à gauche pour gérer les employés de la Mairie de Songon.")
        
        services_uniques = len(set(emp["service"].strip().lower() for emp in st.session_state.employes))
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Employés", len(st.session_state.employes))
        c2.metric("Services actifs", services_uniques)
        c3.metric("Statut", "En ligne")

    elif menu == "➕ Ajouter un employé":
        st.header("Ajouter un nouvel employé")
        with st.form("formulaire_ajout", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                nom = st.text_input("Nom *")
                service = st.text_input("Service *", placeholder="Ex: État civil, Technique...")
            with col2:
                prenom = st.text_input("Prénom *")
                telephone = st.text_input("Téléphone *")

            if st.form_submit_button("➕ Ajouter l'employé", use_container_width=True):
                if nom.strip() and prenom.strip() and service.strip() and telephone.strip():
                    st.session_state.employes.append({
                        "nom": nom.strip(),
                        "prenom": prenom.strip(),
                        "service": service.strip(),
                        "telephone": telephone.strip()
                    })
                    sauvegarder_employes(st.session_state.employes)
                    st.success(f"✅ {prenom} {nom} a été ajouté avec succès !")
                else:
                    st.error("❌ Merci de remplir tous les champs obligatoires.")

    elif menu == "📋 Voir / Modifier / Supprimer":
        st.header("Liste des employés")

        if not st.session_state.employes:
            st.info("Aucun employé enregistré pour le moment.")
        else:
            for i, emp in enumerate(st.session_state.employes):
                with st.expander(f"{emp['prenom']} {emp['nom']} — {emp['service']}"):
                    st.write(f"**Téléphone :** {emp['telephone']}")
                    st.write(f"**Service :** {emp['service']}")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("✏️ Modifier")
                        with st.form(f"form_modif_{i}"):
                            new_nom = st.text_input("Nom", value=emp["nom"], key=f"nom_{i}")
                            new_prenom = st.text_input("Prénom", value=emp["prenom"], key=f"prenom_{i}")
                            new_service = st.text_input("Service", value=emp["service"], key=f"service_{i}")
                            new_tel = st.text_input("Téléphone", value=emp["telephone"], key=f"tel_{i}")

                            if st.form_submit_button("Enregistrer les modifications"):
                                st.session_state.employes[i] = {
                                    "nom": new_nom.strip(),
                                    "prenom": new_prenom.strip(),
                                    "service": new_service.strip(),
                                    "telephone": new_tel.strip()
                                }
                                sauvegarder_employes(st.session_state.employes)
                                st.success("Modifications enregistrées !")
                                st.rerun()

                    with col2:
                        st.subheader("🗑️ Supprimer")
                        st.write("Cette action est irréversible.")
                        if st.button("Supprimer cet employé", key=f"suppr_{i}"):
                            del st.session_state.employes[i]
                            sauvegarder_employes(st.session_state.employes)
                            st.success("Employé supprimé.")
                            st.rerun()

    elif menu == "🔍 Rechercher":
        st.header("Rechercher un employé")
        recherche = st.text_input("Entrez un nom, un prénom ou un service")

        if recherche:
            trouves = [
                emp for emp in st.session_state.employes
                if recherche.lower() in emp["nom"].lower() 
                or recherche.lower() in emp["prenom"].lower()
                or recherche.lower() in emp["service"].lower()
            ]
            if not trouves:
                st.warning("Aucun employé trouvé.")
            else:
                st.success(f"{len(trouves)} résultat(s) trouvé(s)")
                for emp in trouves:
                    st.markdown(f"""
                    <div class="employee-card">
                        <b>{emp['prenom']} {emp['nom']}</b><br>
                        🏢 {emp['service']} — 📞 {emp['telephone']}
                    </div>
                    """, unsafe_allow_html=True)