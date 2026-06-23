# 🎯 Application de Suivi des Objectifs Personnels

Une application web élégante et complète pour suivre, analyser et visualiser vos objectifs personnels avec génération de rapports PDF.

## ✨ Fonctionnalités

### 📊 Dashboard Interactif
- Vue d'ensemble avec métriques clés (total, actifs, complétés, progression moyenne)
- Graphiques interactifs avec Plotly :
  - Progression par catégorie
  - Répartition par statut
  - Évolution temporelle de la progression
  - Comparaison des objectifs
- Filtres avancés (catégorie, statut, priorité)
- Détails complets pour chaque objectif avec graphiques individuels

### ➕ Gestion des Objectifs
- Création d'objectifs avec :
  - Titre, description, catégorie
  - Dates de début et fin
  - Valeur cible et unité de mesure
  - Priorité et statut
- Modification et suppression d'objectifs
- Suivi de la progression avec historique

### 📈 Suivi de Progression
- Enregistrement d'entrées de progression avec dates et notes
- Visualisation de l'évolution dans le temps
- Calcul automatique de la progression en pourcentage
- Prédictions de progression basées sur les tendances

### 🏁 Gestion des Jalons
- Création de jalons intermédiaires pour chaque objectif
- Suivi de l'atteinte des jalons
- Dates cibles et valeurs cibles pour chaque jalon

### 📄 Export PDF
- Génération de rapports PDF professionnels avec ReportLab
- Inclusion de statistiques globales
- Détails complets pour chaque objectif sélectionné
- Export personnalisable (sélection d'objectifs)

### 📊 Analytics Avancés
- Calculs statistiques avec NumPy :
  - Progression moyenne, médiane, écart-type
  - Vélocité de progression
  - Tendance (amélioration, dégradation, stable)
  - Score de performance
  - Prédictions de complétion
- Analyses par catégorie
- Comparaisons entre objectifs

## 🛠️ Technologies Utilisées

- **Frontend + Backend** : Streamlit
- **Calculs** : Python pur + NumPy
- **Visualisation** : Plotly
- **Stockage** : SQLite
- **PDF** : ReportLab
- **Authentification** : Session-based auth
- **Tests** : pytest
- **Gestion des dépendances** : pip
- **Architecture** : Modulaire et orientée objet

## 📁 Structure du Projet

```
projet/
├── app.py                 # Application principale Streamlit
├── core/
│   ├── __init__.py
│   ├── models.py          # Modèles de données (Goal, Milestone, ProgressEntry)
│   ├── storage.py         # Gestion SQLite
│   ├── analytics.py       # Calculs et analyses avec NumPy
│   └── auth.py            # Gestion de l'authentification
├── ui/
│   ├── __init__.py
│   └── dashboard.py       # Dashboard avec visualisations Plotly
├── export/
│   ├── __init__.py
│   └── pdf_report.py      # Génération de rapports PDF
├── tests/                 # Tests unitaires et d'intégration
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_storage.py
│   └── test_analytics.py
├── data/
│   └── database.db        # Base de données SQLite (créée automatiquement)
├── images/                # Images et ressources
│   └── logo.png
├── streamlit/
│   └── config.toml        # Configuration du thème
├── .gitignore            # Fichiers à ignorer par Git
├── requirements.txt       # Dépendances Python
├── README.md             # Documentation
└── LICENSE               # Licence du projet
```

## � Authentification

L'application propose un système complet d'authentification sécurisée :
- Inscription des nouveaux utilisateurs
- Connexion sécurisée
- Gestion des sessions utilisateur
- Protection des routes d'administration

## �🚀 Installation et Utilisation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- SQLite (inclus avec Python)

### Installation

1. Clonez ou téléchargez le dépôt du projet :
```bash
git clone https://github.com/votre-utilisateur/progressia.git
cd progressia
```

2. Créez et activez un environnement virtuel (recommandé) :
```bash
python -m venv venv
.\venv\Scripts\activate  # Sur Windows
source venv/bin/activate  # Sur macOS/Linux
```

3. Installez les dépendances :
```bash
pip install -r requirements.txt
```

### Lancement

Lancez l'application avec Streamlit :
```bash
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse `http://localhost:8501`

## 🎨 Design

L'application utilise une palette de couleurs élégante et moderne :
- **Rose vif** (#E91E63) - Couleur principale
- **Violet** (#9C27B0) - Couleur secondaire
- **Rose clair** (#F8E1F4) - Arrière-plan secondaire
- **Blanc** (#FFFFFF) - Arrière-plan principal

Le design est optimisé pour une expérience utilisateur agréable avec :
- Interface intuitive et moderne
- Graphiques interactifs
- Navigation fluide
- Responsive design

## 📝 Utilisation

### Créer un Objectif

1. Allez dans "➕ Ajouter un Objectif"
2. Remplissez les informations :
   - Titre (ex: "Perdre 10 kg")
   - Catégorie (ex: "Santé")
   - Description
   - Dates de début et fin
   - Valeur cible et unité (ex: 10 kg)
   - Priorité et statut
3. Cliquez sur "Créer l'Objectif"

### Suivre la Progression

1. Allez dans "📈 Suivre la Progression"
2. Sélectionnez un objectif
3. Ajoutez une entrée de progression avec :
   - Date
   - Valeur actuelle
   - Notes (optionnel)
4. Visualisez l'historique et les graphiques

### Générer un Rapport PDF

1. Allez dans "📄 Exporter en PDF"
2. Sélectionnez les objectifs à inclure
3. Cliquez sur "Générer le Rapport PDF"
4. Téléchargez le PDF généré

## 🔧 Configuration

Le fichier `streamlit/config.toml` contient la configuration du thème. Vous pouvez le modifier pour personnaliser les couleurs de l'application.

## 📊 Fonctionnalités Analytics

L'application calcule automatiquement :
- **Vélocité** : Progression par jour
- **Tendance** : Amélioration, dégradation ou stable
- **Score de performance** : Score global basé sur plusieurs facteurs
- **Date de complétion estimée** : Basée sur la vélocité actuelle
- **Prédictions** : Projection de la progression future

## 📊 Fonctionnalités Avancées

### 🔍 Filtres et Recherche
- Filtrage multi-critères (catégorie, statut, priorité)
- Recherche par mots-clés
- Tri personnalisable
- Vues enregistrées

### 📊 Tableau de Bord Interactif
- Widgets personnalisables
- Glisser-déposer pour réorganiser
- Modes d'affichage alternatifs
- Export des données au format CSV/Excel

### 🔄 Synchronisation
- Sauvegarde automatique
- Historique des modifications
- Restauration de versions précédentes
- Export/Import des données

## 🧪 Tests

Pour exécuter les tests unitaires :
```bash
pytest tests/
```

Les tests couvrent :
- Modèles de données
- Logique métier
- Gestion des erreurs
- Sécurité

## 🤝 Contribution

Les contributions sont les bienvenues ! Voici comment contribuer :

1. Forkez le projet
2. Créez une branche (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add some AmazingFeature'`)
4. Poussez vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📄 Licence

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🙏 Remerciements

- [Streamlit](https://streamlit.io/) pour le framework web
- [Plotly](https://plotly.com/) pour les visualisations
- [ReportLab](https://www.reportlab.com/) pour la génération de PDF
- Tous les contributeurs qui ont aidé à améliorer ce projet

## 📞 Support

Pour toute question ou problème, veuillez ouvrir une issue sur GitHub.

## 🗄️ Base de Données

La base de données SQLite est créée automatiquement dans le dossier `data/`. Elle contient trois tables :
- `goals` : Objectifs
- `milestones` : Jalons
- `progress_entries` : Entrées de progression

## 📄 Licence

Ce projet est un projet éducatif.

## 👥 Auteurs

Développé avec ❤️ pour le suivi des objectifs personnels.

---

**Bon suivi de vos objectifs ! 🎯✨**

