"""
Gestion du stockage SQLite pour l'application de suivi des objectifs
"""
import sqlite3
from datetime import date, datetime
from typing import List, Optional
from pathlib import Path

from core.models import Goal, Milestone, ProgressEntry, GoalStatus, Priority, User


class Database:
    """Classe pour gérer la base de données SQLite"""
    
    def __init__(self, db_path: str = "data/database.db"):
        """Initialise la connexion à la base de données"""
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _get_connection(self):
        """Obtient une connexion à la base de données"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialise les tables de la base de données"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Table des utilisateurs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                full_name TEXT,
                is_active BOOLEAN DEFAULT 1,
                is_admin BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        """)
        
        # Mise à jour du schéma si la colonne salt n'existe pas
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'salt' not in columns:
            cursor.execute("ALTER TABLE users ADD COLUMN salt TEXT NOT NULL DEFAULT ''")
            print("Colonne 'salt' ajoutée à la table 'users'")
        
        # Table des sessions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """)
        
        # Table des objectifs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                category TEXT NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                target_value REAL NOT NULL,
                current_value REAL NOT NULL DEFAULT 0,
                unit TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                updated_at TIMESTAMP NOT NULL,
                milestone_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                FOREIGN KEY (milestone_id) REFERENCES milestones (id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """)
        
        # Table des jalons
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS milestones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                target_date DATE NOT NULL,
                target_value REAL NOT NULL,
                achieved BOOLEAN NOT NULL DEFAULT 0,
                achieved_date DATE,
                created_at TIMESTAMP NOT NULL,
                FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
            )
        """)
        
        # Table des entrées de progression
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS progress_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                goal_id INTEGER NOT NULL,
                entry_date DATE NOT NULL,
                value REAL NOT NULL,
                notes TEXT,
                created_at TIMESTAMP NOT NULL,
                FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        conn.close()
    
    # ========== GESTION DES OBJECTIFS ==========
    
    # ===== MÉTHODES POUR LA GESTION DES UTILISATEURS =====
    
    def add_user(self, user: User) -> int:
        """Ajoute un nouvel utilisateur"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash, salt, full_name, is_active, is_admin, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user.username,
                user.email,
                user.password_hash,
                user.salt,
                user.full_name,
                int(user.is_active),
                int(user.is_admin),
                user.created_at.isoformat() if user.created_at else datetime.now().isoformat()
            )
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Récupère un utilisateur par son ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            SELECT * FROM users 
            WHERE id = ?
            """,
            (user_id,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        return self._row_to_user(row)
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Récupère un utilisateur par son nom d'utilisateur"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            SELECT * FROM users 
            WHERE username = ?
            """,
            (username,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        return self._row_to_user(row)
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Récupère un utilisateur par son email"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            SELECT * FROM users 
            WHERE email = ?
            """,
            (email,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        return self._row_to_user(row)
    
    def update_user(self, user: User) -> bool:
        """Met à jour un utilisateur"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            UPDATE users 
            SET username = ?, email = ?, password_hash = ?, salt = ?, full_name = ?, 
                is_active = ?, is_admin = ?, last_login = ?
            WHERE id = ?
            """,
            (
                user.username,
                user.email,
                user.password_hash,
                user.salt,
                user.full_name,
                int(user.is_active),
                int(user.is_admin),
                user.last_login.isoformat() if user.last_login else None,
                user.id
            )
        )
        
        updated = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return updated
    
    def delete_user(self, user_id: int) -> bool:
        """Supprime un utilisateur"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authentifie un utilisateur"""
        user = self.get_user_by_username(username) or self.get_user_by_email(username)
        if not user:
            return None
            
        if user.check_password(password):
            # Mise à jour de la date de dernière connexion
            user.last_login = datetime.now()
            self.update_user(user)
            return user
            
        return None
    
    def create_session(self, user_id: int, expires_in_days: int = 30) -> str:
        """Crée une nouvelle session utilisateur"""
        import secrets
        from datetime import datetime, timedelta
        
        token = secrets.token_urlsafe(64)
        expires_at = datetime.now() + timedelta(days=expires_in_days)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            INSERT INTO user_sessions (user_id, session_token, expires_at)
            VALUES (?, ?, ?)
            """,
            (user_id, token, expires_at.isoformat())
        )
        
        conn.commit()
        conn.close()
        return token
    
    def validate_session(self, token: str) -> Optional[User]:
        """Valide un token de session et retourne l'utilisateur associé"""
        if not token:
            return None
            
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """
            SELECT u.* FROM users u
            JOIN user_sessions s ON u.id = s.user_id
            WHERE s.session_token = ? AND s.expires_at > ?
            """,
            (token, datetime.now().isoformat())
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
            
        return self._row_to_user(row)
    
    def delete_session(self, token: str) -> bool:
        """Supprime une session utilisateur"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "DELETE FROM user_sessions WHERE session_token = ?",
            (token,)
        )
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    # ===== MÉTHODES POUR LA GESTION DES OBJECTIFS =====
    
    def add_goal(self, goal: Goal) -> int:
        """Ajoute un objectif et retourne son ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Créer un jalon par défaut pour le nouvel objectif
        from datetime import datetime
        default_milestone = {
            'goal_id': 0,  # Temporaire, sera mis à jour après l'insertion de l'objectif
            'title': 'Objectif initial',
            'description': 'Objectif principal',
            'target_date': goal.end_date,
            'target_value': goal.target_value,
            'achieved': False,
            'achieved_date': None,
            'created_at': datetime.now()
        }
        
        # Désactiver temporairement la vérification des clés étrangères
        cursor.execute('PRAGMA foreign_keys=OFF')
        
        try:
            # D'abord insérer l'objectif
            cursor.execute("""
                INSERT INTO goals (title, description, category, start_date, end_date,
                                target_value, current_value, unit, priority, status,
                                created_at, updated_at, milestone_id, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """, (
                goal.title, goal.description, goal.category,
                goal.start_date.isoformat(), goal.end_date.isoformat(),
                goal.target_value, goal.current_value, goal.unit,
                goal.priority.value, goal.status.value,
                goal.created_at.isoformat(), goal.updated_at.isoformat(),
                goal.user_id
            ))
            
            goal_id = cursor.lastrowid
            
            # Maintenant créer le jalon par défaut
            cursor.execute("""
                INSERT INTO milestones (goal_id, title, description, target_date, 
                                     target_value, achieved, achieved_date, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                goal_id, default_milestone['title'], default_milestone['description'],
                default_milestone['target_date'].isoformat(), default_milestone['target_value'],
                0,  # achieved = False
                None,  # achieved_date
                datetime.now().isoformat()
            ))
            
            milestone_id = cursor.lastrowid
            
            # Mettre à jour l'objectif avec l'ID du jalon
            cursor.execute("""
                UPDATE goals SET milestone_id = ? WHERE id = ?
            """, (milestone_id, goal_id))
            
            conn.commit()
            return goal_id
            
        except Exception as e:
            conn.rollback()
            raise e
            
        finally:
            # Réactiver la vérification des clés étrangères
            cursor.execute('PRAGMA foreign_keys=ON')
            conn.close()
    
    def get_goal(self, goal_id: int) -> Optional[Goal]:
        """Récupère un objectif par son ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM goals WHERE id = ?", (goal_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return self._row_to_goal(row)
        return None
    
    def get_all_goals(self) -> List[Goal]:
        """Récupère tous les objectifs"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM goals ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_goal(row) for row in rows]
    
    def get_goals_by_status(self, status: GoalStatus) -> List[Goal]:
        """Récupère les objectifs par statut"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM goals WHERE status = ? ORDER BY created_at DESC",
                      (status.value,))
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_goal(row) for row in rows]
    
    def get_goals_by_category(self, category: str) -> List[Goal]:
        """Récupère les objectifs par catégorie"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM goals WHERE category = ? ORDER BY created_at DESC",
                      (category,))
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_goal(row) for row in rows]
    
    def update_goal(self, goal: Goal):
        """Met à jour un objectif"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE goals
            SET title = ?, description = ?, category = ?, start_date = ?,
                end_date = ?, target_value = ?, current_value = ?, unit = ?,
                priority = ?, status = ?, updated_at = ?
            WHERE id = ?
        """, (
            goal.title, goal.description, goal.category,
            goal.start_date.isoformat(), goal.end_date.isoformat(),
            goal.target_value, goal.current_value, goal.unit,
            goal.priority.value, goal.status.value,
            datetime.now().isoformat(), goal.id
        ))
        
        conn.commit()
        conn.close()
    
    def delete_goal(self, goal_id: int):
        """Supprime un objectif et toutes ses données associées"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        
        conn.commit()
        conn.close()
    
    # ===== MÉTHODES D'AIDE POUR LA CONVERSION DES LIGNES =====
    
    def _row_to_user(self, row) -> User:
        """Convertit une ligne de la base de données en objet User"""
        from datetime import datetime
        
        last_login = None
        if row['last_login']:
            try:
                last_login = datetime.fromisoformat(row['last_login'])
            except (ValueError, TypeError):
                pass
                
        created_at = datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.now()
        
        return User(
            id=row['id'],
            username=row['username'],
            email=row['email'],
            password_hash=row['password_hash'],
            salt=row['salt'],  # Ajout du champ salt obligatoire
            full_name=row['full_name'],
            is_active=bool(row['is_active']),
            is_admin=bool(row['is_admin']),
            created_at=created_at,
            last_login=last_login
        )
    
    def _row_to_goal(self, row) -> Goal:
        """Convertit une ligne de base de données en objet Goal"""
        return Goal(
            id=row['id'],
            title=row['title'],
            description=row['description'],
            category=row['category'],
            start_date=date.fromisoformat(row['start_date']),
            end_date=date.fromisoformat(row['end_date']),
            target_value=row['target_value'],
            current_value=row['current_value'],
            unit=row['unit'],
            priority=Priority(row['priority']),
            status=GoalStatus(row['status']),
            created_at=datetime.fromisoformat(row['created_at']) if 'created_at' in row and row['created_at'] else datetime.now(),
            updated_at=datetime.fromisoformat(row['updated_at']) if 'updated_at' in row and row['updated_at'] else datetime.now(),
            user_id=row['user_id'] if 'user_id' in row else 1  # Valeur par défaut 1 si non spécifiée
        )
    
    # ========== GESTION DES JALONS ==========
    
    def add_milestone(self, milestone: Milestone) -> int:
        """Ajoute un jalon et retourne son ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO milestones (goal_id, title, description, target_date,
                                  target_value, achieved, achieved_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            milestone.goal_id, milestone.title, milestone.description,
            milestone.target_date.isoformat(), milestone.target_value,
            1 if milestone.achieved else 0,
            milestone.achieved_date.isoformat() if milestone.achieved_date else None,
            milestone.created_at.isoformat()
        ))
        
        milestone_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return milestone_id
    
    def get_milestones(self, goal_id: int) -> List[Milestone]:
        """Récupère tous les jalons d'un objectif"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM milestones
            WHERE goal_id = ?
            ORDER BY target_date ASC
        """, (goal_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_milestone(row) for row in rows]
    
    def update_milestone(self, milestone: Milestone):
        """Met à jour un jalon"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE milestones
            SET title = ?, description = ?, target_date = ?, target_value = ?,
                achieved = ?, achieved_date = ?
            WHERE id = ?
        """, (
            milestone.title, milestone.description,
            milestone.target_date.isoformat(), milestone.target_value,
            1 if milestone.achieved else 0,
            milestone.achieved_date.isoformat() if milestone.achieved_date else None,
            milestone.id
        ))
        
        conn.commit()
        conn.close()
    
    def delete_milestone(self, milestone_id: int):
        """Supprime un jalon"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM milestones WHERE id = ?", (milestone_id,))
        
        conn.commit()
        conn.close()
    
    def _row_to_milestone(self, row) -> Milestone:
        """Convertit une ligne de base de données en objet Milestone"""
        # Convertir la ligne en dictionnaire si c'est un objet sqlite3.Row
        if hasattr(row, 'keys'):
            row_dict = {key: row[key] for key in row.keys()}
        else:
            row_dict = dict(row)
            
        # Vérifier si la colonne user_id existe dans la table
        user_id = row_dict.get('user_id', 1)  # Valeur par défaut 1 pour la rétrocompatibilité
        
        return Milestone(
            id=row_dict['id'],
            goal_id=row_dict['goal_id'],
            title=row_dict['title'],
            description=row_dict['description'],
            target_date=date.fromisoformat(row_dict['target_date']),
            target_value=row_dict['target_value'],
            achieved=bool(row_dict['achieved']),
            achieved_date=date.fromisoformat(row_dict['achieved_date']) if row_dict['achieved_date'] else None,
            created_at=datetime.fromisoformat(row_dict['created_at']),
            user_id=user_id
        )
    
    # ========== GESTION DES ENTRÉES DE PROGRESSION ==========
    
    def add_progress_entry(self, entry: ProgressEntry) -> int:
        """Ajoute une entrée de progression et retourne son ID"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO progress_entries (goal_id, entry_date, value, notes, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            entry.goal_id, entry.entry_date.isoformat(),
            entry.value, entry.notes, entry.created_at.isoformat()
        ))
        
        entry_id = cursor.lastrowid
        
        # Met à jour la valeur actuelle de l'objectif
        goal = self.get_goal(entry.goal_id)
        if goal:
            goal.current_value = entry.value
            goal.updated_at = datetime.now()
            self.update_goal(goal)
        
        conn.commit()
        conn.close()
        return entry_id
    
    def get_progress_entries(self, goal_id: int) -> List[ProgressEntry]:
        """Récupère toutes les entrées de progression d'un objectif"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM progress_entries
            WHERE goal_id = ?
            ORDER BY entry_date ASC
        """, (goal_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [self._row_to_progress_entry(row) for row in rows]
    
    def delete_progress_entry(self, entry_id: int):
        """Supprime une entrée de progression"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM progress_entries WHERE id = ?", (entry_id,))
        
        conn.commit()
        conn.close()
    
    def _row_to_progress_entry(self, row) -> ProgressEntry:
        """Convertit une ligne de base de données en objet ProgressEntry"""
        return ProgressEntry(
            id=row['id'],
            goal_id=row['goal_id'],
            entry_date=date.fromisoformat(row['entry_date']),
            value=row['value'],
            notes=row['notes'],
            created_at=datetime.fromisoformat(row['created_at'])
        )
    
    # ========== MÉTHODES UTILITAIRES ==========
    
    def get_categories(self) -> List[str]:
        """Récupère toutes les catégories uniques"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT category FROM goals ORDER BY category")
        rows = cursor.fetchall()
        conn.close()
        
        return [row['category'] for row in rows]
