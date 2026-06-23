"""
Module d'analyse et de calculs pour l'application de suivi des objectifs
Utilise NumPy pour les calculs statistiques
"""
import numpy as np
from datetime import date, datetime, timedelta
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

from core.models import Goal, ProgressEntry, GoalStatus


class Analytics:
    """Classe pour effectuer des analyses sur les objectifs et leur progression"""
    
    def __init__(self, goals: List[Goal], progress_entries: Dict[int, List[ProgressEntry]]):
        """
        Initialise l'analyseur avec les données
        
        Args:
            goals: Liste de tous les objectifs
            progress_entries: Dictionnaire {goal_id: [ProgressEntry]} des entrées de progression
        """
        self.goals = goals
        self.progress_entries = progress_entries
    
    # ========== STATISTIQUES GLOBALES ==========
    
    def get_total_goals(self) -> int:
        """Retourne le nombre total d'objectifs"""
        return len(self.goals)
    
    def get_active_goals(self) -> int:
        """Retourne le nombre d'objectifs actifs (en cours)"""
        return len([g for g in self.goals if g.status == GoalStatus.IN_PROGRESS])
    
    def get_completed_goals(self) -> int:
        """Retourne le nombre d'objectifs complétés"""
        return len([g for g in self.goals if g.status == GoalStatus.COMPLETED])
    
    def get_average_progress(self) -> float:
        """Calcule la progression moyenne de tous les objectifs"""
        if not self.goals:
            return 0.0
        
        progress_values = [g.progress for g in self.goals]
        return float(np.mean(progress_values))
    
    def get_median_progress(self) -> float:
        """Calcule la progression médiane"""
        if not self.goals:
            return 0.0
        
        progress_values = [g.progress for g in self.goals]
        return float(np.median(progress_values))
    
    def get_progress_std_dev(self) -> float:
        """Calcule l'écart-type de la progression"""
        if not self.goals or len(self.goals) < 2:
            return 0.0
        
        progress_values = [g.progress for g in self.goals]
        return float(np.std(progress_values))
    
    # ========== ANALYSES PAR CATÉGORIE ==========
    
    def get_progress_by_category(self) -> Dict[str, float]:
        """Retourne la progression moyenne par catégorie"""
        category_progress = defaultdict(list)
        
        for goal in self.goals:
            category_progress[goal.category].append(goal.progress)
        
        return {
            category: float(np.mean(progresses))
            for category, progresses in category_progress.items()
        }
    
    def get_goals_count_by_category(self) -> Dict[str, int]:
        """Retourne le nombre d'objectifs par catégorie"""
        category_count = defaultdict(int)
        
        for goal in self.goals:
            category_count[goal.category] += 1
        
        return dict(category_count)
    
    # ========== ANALYSES TEMPORELLES ==========
    
    def get_progress_over_time(self, goal_id: int) -> Tuple[List[date], List[float]]:
        """
        Retourne l'évolution de la progression dans le temps pour un objectif
        
        Returns:
            Tuple de (dates, progressions) où progressions est en pourcentage
        """
        if goal_id not in self.progress_entries:
            return [], []
        
        entries = sorted(self.progress_entries[goal_id], key=lambda e: e.entry_date)
        goal = next((g for g in self.goals if g.id == goal_id), None)
        
        if not goal:
            return [], []
        
        dates = [e.entry_date for e in entries]
        progressions = []
        
        for entry in entries:
            progress = (entry.value / goal.target_value) * 100 if goal.target_value > 0 else 0
            progressions.append(min(100.0, max(0.0, progress)))
        
        return dates, progressions
    
    def get_velocity(self, goal_id: int) -> float:
        """
        Calcule la vélocité de progression (progression par jour)
        
        Returns:
            Vélocité en pourcentage par jour
        """
        goal = next((g for g in self.goals if g.id == goal_id), None)
        if not goal:
            return 0.0
        
        days_elapsed = goal.days_elapsed
        if days_elapsed == 0:
            return 0.0
        
        return goal.progress / days_elapsed
    
    def get_estimated_completion_date(self, goal_id: int) -> Optional[date]:
        """
        Estime la date de complétion basée sur la vélocité actuelle
        
        Returns:
            Date estimée de complétion ou None si impossible à estimer
        """
        goal = next((g for g in self.goals if g.id == goal_id), None)
        if not goal or goal.progress >= 100:
            return None
        
        velocity = self.get_velocity(goal_id)
        if velocity <= 0:
            return None
        
        remaining_progress = 100 - goal.progress
        days_needed = remaining_progress / velocity
        
        return date.today() + timedelta(days=int(days_needed))
    
    # ========== ANALYSES DE TENDANCE ==========
    
    def get_trend(self, goal_id: int, days: int = 7) -> str:
        """
        Détermine la tendance de progression sur les N derniers jours
        
        Returns:
            "amélioration", "dégradation", ou "stable"
        """
        if goal_id not in self.progress_entries:
            return "stable"
        
        entries = sorted(self.progress_entries[goal_id], key=lambda e: e.entry_date)
        cutoff_date = date.today() - timedelta(days=days)
        
        recent_entries = [e for e in entries if e.entry_date >= cutoff_date]
        
        if len(recent_entries) < 2:
            return "stable"
        
        goal = next((g for g in self.goals if g.id == goal_id), None)
        if not goal:
            return "stable"
        
        # Calculer les progressions
        progressions = []
        for entry in recent_entries:
            progress = (entry.value / goal.target_value) * 100 if goal.target_value > 0 else 0
            progressions.append(progress)
        
        # Calculer la pente (tendance)
        x = np.arange(len(progressions))
        slope = np.polyfit(x, progressions, 1)[0]
        
        if slope > 0.5:
            return "amélioration"
        elif slope < -0.5:
            return "dégradation"
        else:
            return "stable"
    
    def get_weekly_progress(self, goal_id: int, weeks: int = 4) -> List[Dict]:
        """
        Retourne la progression hebdomadaire pour les N dernières semaines
        
        Returns:
            Liste de dictionnaires avec 'week', 'start_date', 'end_date', 'progress'
        """
        if goal_id not in self.progress_entries:
            return []
        
        entries = sorted(self.progress_entries[goal_id], key=lambda e: e.entry_date)
        goal = next((g for g in self.goals if g.id == goal_id), None)
        
        if not goal:
            return []
        
        today = date.today()
        weekly_data = []
        
        for i in range(weeks):
            week_end = today - timedelta(weeks=i)
            week_start = week_end - timedelta(days=6)
            
            week_entries = [
                e for e in entries
                if week_start <= e.entry_date <= week_end
            ]
            
            if week_entries:
                max_value = max(e.value for e in week_entries)
                progress = (max_value / goal.target_value) * 100 if goal.target_value > 0 else 0
            else:
                progress = 0
            
            weekly_data.append({
                'week': weeks - i,
                'start_date': week_start,
                'end_date': week_end,
                'progress': min(100.0, max(0.0, progress))
            })
        
        return list(reversed(weekly_data))
    
    # ========== PRÉDICTIONS ==========
    
    def predict_future_progress(self, goal_id: int, days_ahead: int = 30) -> List[Tuple[date, float]]:
        """
        Prédit la progression future basée sur la tendance actuelle
        
        Returns:
            Liste de tuples (date, progression_prédite)
        """
        goal = next((g for g in self.goals if g.id == goal_id), None)
        if not goal:
            return []
        
        dates, progressions = self.get_progress_over_time(goal_id)
        
        if len(progressions) < 2:
            # Pas assez de données, utiliser la vélocité actuelle
            velocity = self.get_velocity(goal_id)
            predictions = []
            for i in range(1, days_ahead + 1):
                future_date = date.today() + timedelta(days=i)
                predicted_progress = min(100.0, goal.progress + (velocity * i))
                predictions.append((future_date, predicted_progress))
            return predictions
        
        # Utiliser une régression linéaire pour prédire
        x = np.array([(d - dates[0]).days for d in dates])
        y = np.array(progressions)
        
        # Ajuster un polynôme de degré 1 (linéaire)
        coeffs = np.polyfit(x, y, 1)
        
        predictions = []
        last_x = (dates[-1] - dates[0]).days if dates else 0
        
        for i in range(1, days_ahead + 1):
            future_date = date.today() + timedelta(days=i)
            future_x = last_x + i
            predicted_progress = np.polyval(coeffs, future_x)
            predicted_progress = min(100.0, max(0.0, predicted_progress))
            predictions.append((future_date, predicted_progress))
        
        return predictions
    
    # ========== ANALYSES COMPARATIVES ==========
    
    def compare_goals(self, goal_ids: List[int]) -> Dict:
        """
        Compare plusieurs objectifs
        
        Returns:
            Dictionnaire avec des statistiques comparatives
        """
        selected_goals = [g for g in self.goals if g.id in goal_ids]
        
        if not selected_goals:
            return {}
        
        progressions = [g.progress for g in selected_goals]
        velocities = [self.get_velocity(g.id) for g in selected_goals]
        
        return {
            'average_progress': float(np.mean(progressions)),
            'median_progress': float(np.median(progressions)),
            'max_progress': float(np.max(progressions)),
            'min_progress': float(np.min(progressions)),
            'average_velocity': float(np.mean(velocities)),
            'std_dev_progress': float(np.std(progressions)) if len(progressions) > 1 else 0.0
        }
    
    # ========== STATISTIQUES DE PERFORMANCE ==========
    
    def get_performance_score(self, goal_id: int) -> float:
        """
        Calcule un score de performance (0-100) basé sur plusieurs facteurs
        
        Facteurs:
        - Progression actuelle (40%)
        - Vélocité (30%)
        - Respect des jalons (20%)
        - Tendance (10%)
        """
        goal = next((g for g in self.goals if g.id == goal_id), None)
        if not goal:
            return 0.0
        
        # Score de progression (0-40)
        progress_score = goal.progress * 0.4
        
        # Score de vélocité (0-30)
        velocity = self.get_velocity(goal_id)
        expected_velocity = 100 / goal.total_days if goal.total_days > 0 else 0
        if expected_velocity > 0:
            velocity_ratio = min(1.0, velocity / expected_velocity)
        else:
            velocity_ratio = 0.0
        velocity_score = velocity_ratio * 30
        
        # Score de tendance (0-10)
        trend = self.get_trend(goal_id)
        if trend == "amélioration":
            trend_score = 10
        elif trend == "stable":
            trend_score = 5
        else:
            trend_score = 0
        
        total_score = progress_score + velocity_score + trend_score
        return min(100.0, max(0.0, total_score))

