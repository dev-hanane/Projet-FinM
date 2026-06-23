"""
Module du tableau de bord avec visualisations Plotly
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, datetime, timedelta
from typing import List, Dict
import pandas as pd
import os
import base64

from core.storage import Database
from core.models import Goal, GoalStatus, Priority
from core.analytics import Analytics


def image_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def show_dashboard():
    """Affiche le tableau de bord principal"""
    db = Database()
    
    # Récupérer tous les objectifs
    all_goals = db.get_all_goals()
    
    # Préparer les données pour l'analytics
    progress_entries_dict = {}
    for goal in all_goals:
        entries = db.get_progress_entries(goal.id)
        progress_entries_dict[goal.id] = entries
    
    analytics = Analytics(all_goals, progress_entries_dict)
    
    # ========== MÉTRIQUES PRINCIPALES EN HAUT ==========
    st.markdown("### Vue d'ensemble")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Icônes SVG avec dégradé (couleurs du logo)
    total_icon = """
    <svg width="50" height="50" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="gradient1" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
                <stop offset="50%" style="stop-color:#764ba2;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#f093fb;stop-opacity:1" />
            </linearGradient>
        </defs>
        <path d="M9 11L12 14L22 4" stroke="url(#gradient1)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M21 12V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H16" stroke="url(#gradient1)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
    
    active_icon = """
    <svg width="50" height="50" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="gradient2" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
                <stop offset="50%" style="stop-color:#764ba2;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#f093fb;stop-opacity:1" />
            </linearGradient>
        </defs>
        <circle cx="12" cy="12" r="10" stroke="url(#gradient2)" stroke-width="2.5"/>
        <path d="M12 6V12L16 14" stroke="url(#gradient2)" stroke-width="2.5" stroke-linecap="round"/>
    </svg>
    """
    
    completed_icon = """
    <svg width="50" height="50" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="gradient3" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
                <stop offset="50%" style="stop-color:#764ba2;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#f093fb;stop-opacity:1" />
            </linearGradient>
        </defs>
        <path d="M22 11.08V12C21.9988 14.1564 21.3005 16.2547 20.0093 17.9818C18.7182 19.7088 16.9033 20.9725 14.8354 21.5839C12.7674 22.1953 10.5573 22.1219 8.47047 21.3746C6.38368 20.6273 4.51579 19.2461 3.12676 17.4071C1.73773 15.568 0.900529 13.3569 0.724783 11.1313C0.549037 8.90564 1.04441 6.69087 2.15381 4.81594C3.26322 2.94101 4.92108 1.49807 6.89789 0.675219C8.8747 -0.147629 11.0707 -0.220996 13.0976 0.356977C15.1245 0.93495 16.8902 2.07926 18.14 3.60024" stroke="url(#gradient3)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M22 4L12 14.01L9 11.01" stroke="url(#gradient3)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
    
    progress_icon = """
    <svg width="50" height="50" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="gradient4" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#667eea;stop-opacity:1" />
                <stop offset="50%" style="stop-color:#764ba2;stop-opacity:1" />
                <stop offset="100%" style="stop-color:#f093fb;stop-opacity:1" />
            </linearGradient>
        </defs>
        <path d="M3 3V21H21" stroke="url(#gradient4)" stroke-width="2.5" stroke-linecap="round"/>
        <path d="M7 16L12 11L16 15L21 10" stroke="url(#gradient4)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M21 10V4H15" stroke="url(#gradient4)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
    
    with col1:
        total_goals = analytics.get_total_goals()
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-card-icon">{total_icon}</div>
                <div class="stat-card-title">Total Objectifs</div>
                <div class="stat-card-value">{total_goals}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        active_goals = analytics.get_active_goals()
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-card-icon">{active_icon}</div>
                <div class="stat-card-title">Objectifs Actifs</div>
                <div class="stat-card-value">{active_goals}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        completed_goals = analytics.get_completed_goals()
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-card-icon">{completed_icon}</div>
                <div class="stat-card-title">Objectifs Complétés</div>
                <div class="stat-card-value">{completed_goals}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_progress = analytics.get_average_progress()
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-card-icon">{progress_icon}</div>
                <div class="stat-card-title">Progression Moyenne</div>
                <div class="stat-card-value">{avg_progress:.1f}%</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # ========== FILTRES ==========
    st.write("")  # Espace supplémentaire
    st.write("")  # Espace supplémentaire
    st.write("")  # Espace supplémentaire
    st.write("")  # Espace supplémentaire
    st.markdown("### 🔍 Filtres")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        categories = db.get_categories()
        selected_category = st.selectbox(
            "Catégorie",
            options=["Toutes"] + categories,
            key="filter_category"
        )
    
    with col2:
        status_options = ["Tous"] + [status.value for status in GoalStatus]
        selected_status = st.selectbox(
            "Statut",
            options=status_options,
            key="filter_status"
        )
    
    with col3:
        priority_options = ["Toutes"] + [p.value for p in Priority]
        selected_priority = st.selectbox(
            "Priorité",
            options=priority_options,
            key="filter_priority"
        )
    
    # Filtrer les objectifs
    filtered_goals = all_goals
    if selected_category != "Toutes":
        filtered_goals = [g for g in filtered_goals if g.category == selected_category]
    if selected_status != "Tous":
        status_enum = GoalStatus(selected_status)
        filtered_goals = [g for g in filtered_goals if g.status == status_enum]
    if selected_priority != "Toutes":
        priority_enum = Priority(selected_priority)
        filtered_goals = [g for g in filtered_goals if g.priority == priority_enum]
    
    st.divider()
    
    # ========== GRAPHIQUES ==========
    if filtered_goals:
        # Graphique 1: Progression par catégorie
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Progression par Catégorie")
            progress_by_category = analytics.get_progress_by_category()
            
            if progress_by_category:
                fig = px.bar(
                    x=list(progress_by_category.keys()),
                    y=list(progress_by_category.values()),
                    labels={'x': 'Catégorie', 'y': 'Progression (%)'},
                    color=list(progress_by_category.values()),
                    color_continuous_scale=[[0, '#667eea'], [0.5, '#764ba2'], [1, '#f093fb']],
                    text=[f"{v:.1f}%" for v in progress_by_category.values()]
                )
                fig.update_traces(textposition='outside')
                fig.update_layout(
                    showlegend=False,
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Répartition par Statut")
            status_counts = {}
            for goal in filtered_goals:
                status_counts[goal.status.value] = status_counts.get(goal.status.value, 0) + 1
            
            if status_counts:
                fig = px.pie(
                    values=list(status_counts.values()),
                    names=list(status_counts.keys()),
                    color_discrete_sequence=['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe']
                )
                fig.update_layout(
                    height=400,
                    showlegend=True,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        
        # Graphique 3: Comparaison des objectifs
        st.markdown("#### Comparaison des Objectifs")
        
        goal_names = [g.title[:30] for g in filtered_goals]
        goal_progress = [g.progress for g in filtered_goals]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=goal_names,
            y=goal_progress,
            marker=dict(
                color=goal_progress,
                colorscale=[[0, '#667eea'], [0.5, '#764ba2'], [1, '#f093fb']],
                showscale=True,
                colorbar=dict(title="Progression (%)")
            ),
            text=[f"{p:.1f}%" for p in goal_progress],
            textposition='outside'
        ))
        
        fig.update_layout(
            xaxis_title="Objectifs",
            yaxis_title="Progression (%)",
            height=400,
            xaxis_tickangle=-45,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.divider()
        
        # ========== LISTE DES OBJECTIFS ==========
        st.markdown("### Liste des Objectifs")
        
        for goal in filtered_goals:
            with st.expander(f"{goal.title} - {goal.progress:.1f}%", expanded=False):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**Description:** {goal.description}")
                    st.write(f"**Catégorie:** {goal.category}")
                    st.write(f"**Statut:** {goal.status.value}")
                    st.write(f"**Priorité:** {goal.priority.value}")
                    st.write(f"**Période:** {goal.start_date} → {goal.end_date}")
                    st.write(f"**Progression:** {goal.current_value} / {goal.target_value} {goal.unit}")
                
                with col2:
                    # Barre de progression
                    st.progress(goal.progress / 100)
                    st.write(f"**Jours restants:** {goal.days_remaining}")
                    st.write(f"**Jours écoulés:** {goal.days_elapsed}")
                    
                    # Statistiques supplémentaires
                    velocity = analytics.get_velocity(goal.id)
                    trend = analytics.get_trend(goal.id)
                    performance = analytics.get_performance_score(goal.id)
                    
                    st.metric("Vélocité", f"{velocity:.2f}%/jour")
                    st.write(f"**Tendance:** {trend}")
                    st.metric("Score Performance", f"{performance:.1f}/100")
                    
                    # Graphique de progression pour cet objectif
                    dates, progressions = analytics.get_progress_over_time(goal.id)
                    if dates:
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(
                            x=dates,
                            y=progressions,
                            mode='lines+markers',
                            name='Progression',
                            line=dict(color='#667eea', width=3),
                            marker=dict(size=8, color='#764ba2'),
                            fill='tonexty',
                            fillcolor='rgba(102, 126, 234, 0.1)'
                        ))
                        fig.update_layout(
                            title=f"Progression: {goal.title}",
                            xaxis_title="Date",
                            yaxis_title="Progression (%)",
                            height=300,
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            showlegend=False,
                            font=dict(color='#0B2545')
                        )
                        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Aucun objectif ne correspond aux filtres sélectionnés.")


def show_goal_details(goal_id: int, db: Database = None):
    """Affiche les détails d'un objectif spécifique"""
    if db is None:
        db = Database()
    goal = db.get_goal(goal_id)
    
    if not goal:
        st.error("Objectif non trouvé")
        return
    
    st.markdown(f"## {goal.title}")
    
    # Informations générales
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Progression", f"{goal.progress:.1f}%")
    with col2:
        st.metric("Jours restants", goal.days_remaining)
    with col3:
        st.metric("Valeur actuelle", f"{goal.current_value} {goal.unit}")
    
    # Graphique de progression détaillé
    entries = db.get_progress_entries(goal_id)
    analytics = Analytics([goal], {goal_id: entries})
    
    dates, progressions = analytics.get_progress_over_time(goal_id)
    
    if dates:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=progressions,
            mode='lines+markers',
            name='Progression réelle',
            line=dict(color='#667eea', width=3),
            marker=dict(size=8, color='#764ba2')
        ))
        
        # Ajouter la prédiction
        predictions = analytics.predict_future_progress(goal_id, 30)
        if predictions:
            pred_dates, pred_progress = zip(*predictions)
            fig.add_trace(go.Scatter(
                x=list(pred_dates),
                y=list(pred_progress),
                mode='lines',
                name='Prédiction',
                line=dict(color='#f093fb', width=2, dash='dash')
            ))
        
        fig.update_layout(
            title="Évolution de la Progression",
            xaxis_title="Date",
            yaxis_title="Progression (%)",
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#0B2545')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Jalons
    milestones = db.get_milestones(goal_id)
    if milestones:
        st.markdown("### Jalons")
        for milestone in milestones:
            status_text = "✓ Atteint" if milestone.achieved else "○ En attente"
            st.write(f"**{status_text}** - **{milestone.title}** - {milestone.target_date}")
            if milestone.description:
                st.caption(milestone.description)
