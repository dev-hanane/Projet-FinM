"""
Modèles de données pour l'application de suivi des objectifs
"""
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from enum import Enum
import hashlib
import secrets
import os
import base64


class GoalStatus(Enum):
    """Statut d'un objectif"""
    NOT_STARTED = "non_commencé"
    IN_PROGRESS = "en_cours"
    COMPLETED = "terminé"
    ON_HOLD = "en_pause"
    CANCELLED = "annulé"


class Priority(Enum):
    """Priorité d'un objectif"""
    LOW = "faible"
    MEDIUM = "moyenne"
    HIGH = "élevée"
    URGENT = "urgente"


@dataclass
class Goal:
    """Modèle représentant un objectif"""
    id: Optional[int]
    title: str
    description: str
    category: str
    start_date: date
    end_date: date
    target_value: float  # Valeur cible (ex: 10 kg, 100 km, etc.)
    current_value: float  # Valeur actuelle
    unit: str  # Unité de mesure (kg, km, heures, etc.)
    priority: Priority
    status: GoalStatus
    created_at: datetime
    updated_at: datetime
    user_id: int  # Ajout de la référence à l'utilisateur
    
    @property
    def progress(self) -> float:
        """Calcule le pourcentage de progression"""
        if self.target_value == 0:
            return 0.0
        progress = (self.current_value / self.target_value) * 100
        return min(100.0, max(0.0, progress))
    
    @property
    def days_remaining(self) -> int:
        """Calcule le nombre de jours restants"""
        today = date.today()
        if today > self.end_date:
            return 0
        return (self.end_date - today).days
    
    @property
    def days_elapsed(self) -> int:
        """Calcule le nombre de jours écoulés"""
        today = date.today()
        if today < self.start_date:
            return 0
        return (today - self.start_date).days
    
    @property
    def total_days(self) -> int:
        """Calcule le nombre total de jours"""
        return (self.end_date - self.start_date).days


@dataclass
class Milestone:
    """Modèle représentant une étape/jalon d'un objectif"""
    id: Optional[int]
    goal_id: int
    title: str
    description: str
    target_date: date
    target_value: float
    achieved: bool
    achieved_date: Optional[date]
    created_at: datetime
    user_id: int  # Ajout de la référence à l'utilisateur


@dataclass
class ProgressEntry:
    """Modèle représentant une entrée de progression"""
    id: Optional[int]
    goal_id: int
    entry_date: date
    value: float
    notes: str
    created_at: datetime
    user_id: int  # Référence à l'utilisateur propriétaire


@dataclass
class User:
    """Modèle représentant un utilisateur"""
    id: Optional[int]
    username: str
    email: str
    password_hash: str
    salt: str
    full_name: Optional[str] = None
    is_admin: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None
    is_active: bool = True

    @staticmethod
    def generate_salt() -> str:
        """Génère un sel aléatoire sécurisé"""
        return secrets.token_hex(16)

    @staticmethod
    def hash_password(password: str, salt: str) -> str:
        """Hache un mot de passe avec un sel donné"""
        return hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # Nombre d'itérations recommandé par OWASP
        ).hex()

    def set_password(self, password: str) -> None:
        """Définit le mot de passe de l'utilisateur"""
        if not password:
            raise ValueError("Le mot de passe ne peut pas être vide")
        self.salt = User.generate_salt()
        self.password_hash = User.hash_password(password, self.salt)

    def check_password(self, password: str) -> bool:
        """Vérifie si le mot de passe fourni est correct"""
        if not password or not self.password_hash or not self.salt:
            return False
        return secrets.compare_digest(
            self.password_hash,
            User.hash_password(password, self.salt)
        )

    @property
    def is_authenticated(self) -> bool:
        """Vérifie si l'utilisateur est authentifié"""
        return self.is_active

    @property
    def is_anonymous(self) -> bool:
        """Toujours False pour les utilisateurs authentifiés"""
        return False

    def get_id(self) -> str:
        """Retourne l'ID de l'utilisateur sous forme de chaîne"""
        return str(self.id)

    def to_dict(self) -> Dict[str, Any]:
        """Convertit l'utilisateur en dictionnaire (sans le mot de passe)"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'is_admin': self.is_admin,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """Crée une instance User à partir d'un dictionnaire"""
        return cls(
            id=data.get('id'),
            username=data['username'],
            email=data['email'],
            password_hash=data['password_hash'],
            salt=data['salt'],
            full_name=data.get('full_name'),
            is_admin=data.get('is_admin', False),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            last_login=datetime.fromisoformat(data['last_login']) if data.get('last_login') else None,
            is_active=data.get('is_active', True)
        )
