"""
Module de génération de rapports PDF avec ReportLab
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import date, datetime
from typing import List, Optional
from io import BytesIO

from core.storage import Database
from core.models import Goal, GoalStatus
from core.analytics import Analytics


class PDFReportGenerator:
    """Générateur de rapports PDF"""
    
    def __init__(self):
        """Initialise le générateur"""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configure les styles personnalisés"""
        # Style de titre principal - Deep Blue Sea
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#0B2545'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Style de sous-titre
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#134074'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Style de texte normal
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=6
        ))
    
    def generate_report(self, goal_ids: Optional[List[int]] = None, 
                       output_path: Optional[str] = None) -> BytesIO:
        """
        Génère un rapport PDF
        
        Args:
            goal_ids: Liste des IDs d'objectifs à inclure (None = tous)
            output_path: Chemin de sortie (None = retourne BytesIO)
        
        Returns:
            BytesIO contenant le PDF ou None si output_path est fourni
        """
        db = Database()
        
        if goal_ids:
            goals = [db.get_goal(gid) for gid in goal_ids if db.get_goal(gid)]
        else:
            goals = db.get_all_goals()
        
        if not goals:
            raise ValueError("Aucun objectif à inclure dans le rapport")
        
        # Préparer les données pour l'analytics
        progress_entries_dict = {}
        for goal in goals:
            entries = db.get_progress_entries(goal.id)
            progress_entries_dict[goal.id] = entries
        
        analytics = Analytics(goals, progress_entries_dict)
        
        # Créer le document
        if output_path:
            doc = SimpleDocTemplate(output_path, pagesize=A4)
            buffer = None
        else:
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
        
        # Construire le contenu
        story = []
        
        # Page de titre
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph("PROGRESSIA", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("Rapport de Progression", ParagraphStyle(
            name='Subtitle',
            parent=self.styles['Heading2'],
            fontSize=18,
            textColor=colors.HexColor('#134074'),
            alignment=TA_CENTER
        )))
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(
            f"Généré le {date.today().strftime('%d/%m/%Y')}",
            self.styles['CustomBody']
        ))
        story.append(PageBreak())
        
        # Vue d'ensemble
        story.append(Paragraph("Vue d'ensemble", self.styles['CustomHeading2']))
        
        overview_data = [
            ['Métrique', 'Valeur'],
            ['Total des objectifs', str(analytics.get_total_goals())],
            ['Objectifs actifs', str(analytics.get_active_goals())],
            ['Objectifs complétés', str(analytics.get_completed_goals())],
            ['Progression moyenne', f"{analytics.get_average_progress():.1f}%"],
            ['Progression médiane', f"{analytics.get_median_progress():.1f}%"]
        ]
        
        overview_table = Table(overview_data, colWidths=[3*inch, 2*inch])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0B2545')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#EEF4ED')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#134074')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EEF4ED')])
        ]))
        
        story.append(overview_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Progression par catégorie
        progress_by_category = analytics.get_progress_by_category()
        if progress_by_category:
            story.append(Paragraph("Progression par Catégorie", self.styles['CustomHeading2']))
            
            category_data = [['Catégorie', 'Progression (%)']]
            for category, progress in progress_by_category.items():
                category_data.append([category, f"{progress:.1f}%"])
            
            category_table = Table(category_data, colWidths=[3*inch, 2*inch])
            category_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#134074')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#EEF4ED')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#134074')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EEF4ED')])
            ]))
            
            story.append(category_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Détails par objectif
        story.append(Paragraph("Détails des Objectifs", self.styles['CustomHeading2']))
        
        for goal in goals:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph(
                f"🎯 {goal.title}",
                self.styles['Heading3']
            ))
            
            goal_info = [
                ['Description', goal.description or 'Aucune description'],
                ['Catégorie', goal.category],
                ['Statut', goal.status.value],
                ['Priorité', goal.priority.value],
                ['Date de début', goal.start_date.strftime('%d/%m/%Y')],
                ['Date de fin', goal.end_date.strftime('%d/%m/%Y')],
                ['Valeur cible', f"{goal.target_value} {goal.unit}"],
                ['Valeur actuelle', f"{goal.current_value} {goal.unit}"],
                ['Progression', f"{goal.progress:.1f}%"],
                ['Jours restants', str(goal.days_remaining)],
                ['Jours écoulés', str(goal.days_elapsed)]
            ]
            
            goal_table = Table(goal_info, colWidths=[2*inch, 3*inch])
            goal_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#EEF4ED')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#8DA9C4')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(goal_table)
            
            # Statistiques supplémentaires
            velocity = analytics.get_velocity(goal.id)
            trend = analytics.get_trend(goal.id)
            performance = analytics.get_performance_score(goal.id)
            
            stats_text = f"<b>Vélocité:</b> {velocity:.2f}%/jour | "
            stats_text += f"<b>Tendance:</b> {trend} | "
            stats_text += f"<b>Score de performance:</b> {performance:.1f}/100"
            
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph(stats_text, self.styles['CustomBody']))
            
            # Jalons
            milestones = db.get_milestones(goal.id)
            if milestones:
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph("Jalons:", self.styles['Heading4']))
                
                milestone_data = [['Jalon', 'Date cible', 'Statut']]
                for milestone in milestones:
                    status = "✅ Atteint" if milestone.achieved else "⏳ En attente"
                    milestone_data.append([
                        milestone.title,
                        milestone.target_date.strftime('%d/%m/%Y'),
                        status
                    ])
                
                milestone_table = Table(milestone_data, colWidths=[2.5*inch, 1.5*inch, 1*inch])
                milestone_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8DA9C4')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#0B2545')),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#134074')),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EEF4ED')])
                ]))
                
                story.append(milestone_table)
            
            story.append(Spacer(1, 0.3*inch))
        
        # Pied de page
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(
            f"Rapport généré automatiquement le {datetime.now().strftime('%d/%m/%Y à %H:%M')}",
            ParagraphStyle(
                name='Footer',
                parent=self.styles['Normal'],
                fontSize=8,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
        ))
        
        # Construire le PDF
        doc.build(story)
        
        if buffer:
            buffer.seek(0)
            return buffer
        return None

