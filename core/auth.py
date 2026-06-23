"""
Gestion de l'authentification des utilisateurs
"""
from typing import Optional, Tuple
import streamlit as st
from core.storage import Database
from core.models import User

db = Database()

def register_user(username: str, email: str, password: str, full_name: str) -> Tuple[bool, str]:
    """
    Enregistre un nouvel utilisateur
    
    Args:
        username: Nom d'utilisateur
        email: Adresse email
        password: Mot de passe en clair
        full_name: Nom complet de l'utilisateur
        
    Returns:
        Tuple[bool, str]: (succès, message)
    """
    # Vérification des champs obligatoires
    if not all([username, email, password, full_name]):
        return False, "Tous les champs sont obligatoires"
    
    # Vérification de l'unicité du nom d'utilisateur
    if db.get_user_by_username(username):
        return False, "Ce nom d'utilisateur est déjà utilisé"
    
    # Vérification de l'unicité de l'email
    if db.get_user_by_email(email):
        return False, "Cette adresse email est déjà utilisée"
    
    # Création du nouvel utilisateur
    user = User(
        id=None,  # L'ID sera généré par la base de données
        username=username,
        email=email,
        password_hash='',  # Initialisé avec une chaîne vide, sera défini par set_password
        salt='',           # Initialisé avec une chaîne vide, sera généré par set_password
        full_name=full_name
    )
    user.set_password(password)  # Génère le sel et le hash du mot de passe
    
    # Enregistrement dans la base de données
    try:
        db.add_user(user)
        return True, "Inscription réussie ! Vous pouvez maintenant vous connecter."
    except Exception as e:
        return False, f"Erreur lors de l'inscription : {str(e)}"

def login_user(identifier: str, password: str) -> Tuple[bool, str, Optional[User]]:
    """
    Connecte un utilisateur
    
    Args:
        identifier: Nom d'utilisateur ou email
        password: Mot de passe en clair
        
    Returns:
        Tuple[bool, str, Optional[User]]: (succès, message, utilisateur)
    """
    if not identifier or not password:
        return False, "Veuillez remplir tous les champs", None
    
    # Tentative d'authentification
    user = db.authenticate_user(identifier, password)
    
    if not user:
        return False, "Identifiants incorrects", None
    
    if not user.is_active:
        return False, "Ce compte est désactivé", None
    
    # Création de la session
    session_token = db.create_session(user.id)
    st.session_state['session_token'] = session_token
    st.session_state['user'] = user.to_dict()
    
    return True, f"Bienvenue, {user.full_name} !", user

def logout_user():
    """Déconnecte l'utilisateur courant"""
    session_token = st.session_state.get('session_token')
    if session_token:
        db.delete_session(session_token)
    
    # Nettoyage de la session
    if 'session_token' in st.session_state:
        del st.session_state['session_token']
    if 'user' in st.session_state:
        del st.session_state['user']

def get_current_user() -> Optional[User]:
    """
    Récupère l'utilisateur actuellement connecté
    
    Returns:
        Optional[User]: L'utilisateur connecté ou None
    """
    # Vérifie si l'utilisateur est déjà dans la session
    if 'user' in st.session_state and st.session_state.user:
        user_data = st.session_state.user
        user = User(
            id=user_data['id'],
            username=user_data['username'],
            email=user_data['email'],
            full_name=user_data['full_name'],
            is_active=user_data['is_active'],
            is_admin=user_data['is_admin']
        )
        user.password_hash = user_data.get('password_hash', '')
        return user
    
    # Vérifie la session via le token
    session_token = st.session_state.get('session_token')
    if not session_token:
        return None
    
    # Valide le token de session
    user = db.validate_session(session_token)
    if not user:
        # Token invalide ou expiré
        if 'session_token' in st.session_state:
            del st.session_state['session_token']
        if 'user' in st.session_state:
            del st.session_state['user']
        return None
    
    # Met à jour la session
    st.session_state['user'] = user.to_dict()
    return user

def login_required():
    """
    Décorateur pour les pages nécessitant une authentification
    Redirige vers la page de connexion si l'utilisateur n'est pas connecté
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                st.session_state['redirect_after_login'] = st.experimental_get_query_params().get('page', [''])[0]
                st.session_state['show_login'] = True
                st.rerun()
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator

def admin_required():
    """
    Décorateur pour les pages nécessitant des droits administrateur
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                st.session_state['redirect_after_login'] = st.experimental_get_query_params().get('page', [''])[0]
                st.session_state['show_login'] = True
                st.rerun()
                return
                
            if not user.is_admin:
                st.error("Accès refusé. Droits administrateur requis.")
                return
                
            return func(*args, **kwargs)
        return wrapper
    return decorator
