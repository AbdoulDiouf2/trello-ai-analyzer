# 🚀 Analyseur Trello avec IA

Une application Python complète qui se connecte à l'API Trello et analyse vos boards avec l'intelligence artificielle (Groq Llama) pour générer des résumés et insights automatiques. Disponible en **interface web interactive** et **ligne de commande**.

## 🎯 Fonctionnalités

### 🖥️ Interface Web Interactive (Streamlit)

- **Dashboard en temps réel** : Visualisation moderne de vos données Trello
- **Métriques KPI** : Cartes totales, taux de completion, cartes en retard
- **Graphiques interactifs** : Barres, secteurs, heatmaps, timeline
- **Filtres dynamiques** : Par board, statut, membre, cartes en retard
- **Analyse IA intégrée** : Résumés et insights avec un clic
- **Rapport de mission** : Génération de rapports professionnels
- **Export facile** : CSV, Markdown, téléchargement direct

### 📱 Interface Ligne de Commande

- **Connexion API Trello** : Récupération automatique de tous vos boards, listes et cartes
- **Analyse IA** : Résumés intelligents des cartes avec Groq Llama-3.1-8b-instant
- **Filtrage avancé** : Par statut, membre assigné, cartes en retard
- **Rapports automatiques** : Génération de rapports Markdown détaillés
- **Interface CLI** : Utilisation simple depuis le terminal

## 📋 Prérequis

- Python 3.7+
- Compte Trello avec accès API
- Clé API Groq

## 🔧 Installation

1. **Cloner ou télécharger le projet**
```bash
git clone <votre-repo>
cd trello-analyzer
```

2. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

3. **Configurer les variables d'environnement**
```bash
cp .env.example .env
```

Éditez le fichier `.env` avec vos clés API :

```env
TRELLO_API_KEY=votre_cle_api_trello
TRELLO_TOKEN=votre_token_trello
GROQ_API_KEY=votre_cle_groq
```

## 🔑 Obtenir les clés API

### Trello API

1. **Obtenir la clé API** :
   - Allez sur https://trello.com/app-key
   - Connectez-vous à votre compte Trello
   - Copiez votre "Key" (clé API)

2. **Générer le token** :
   - Sur la même page, cliquez sur "Token"
   - Autorisez l'application
   - Copiez le token généré

### Groq API

1. **Créer un compte Groq** :
   - Allez sur [https://console.groq.com](https://console.groq.com)
   - Créez un compte ou connectez-vous

2. **Générer une clé API** :
   - Allez dans "API Keys"
   - Cliquez sur "Create API Key"
   - Copiez la clé générée

## 🚀 Utilisation

### 🖥️ Interface Web (Recommandée)

**Lancer le dashboard interactif :**

```bash
streamlit run trello_dashboard.py
```

L'interface s'ouvrira automatiquement dans votre navigateur à `http://localhost:8501`

#### Fonctionnalités du Dashboard

##### 📊 Onglet "Vue d'ensemble"

- Métriques KPI en temps réel
- Graphiques interactifs (barres, secteurs, timeline)
- Répartition par board et statut

##### 🤖 Onglet "Analyse IA"

- Cliquez sur "🚀 Générer l'analyse IA"
- Résumés intelligents par board
- Insights prioritaires globaux

##### 📋 Onglet "Détails des cartes"

- Tableau interactif filtrable
- Vue détaillée de chaque carte
- Liens directs vers Trello

##### 📈 Onglet "Statistiques"

- Graphiques par membre
- Heatmap board × statut
- Évolution de l'activité

#### Filtres Interactifs (Sidebar)

- **Boards** : Sélectionner les projets à analyser
- **Statuts** : Filtrer par état des tâches
- **Membres** : Voir les tâches d'une personne
- **En retard** : Afficher uniquement les cartes en retard

#### Export et Rapports

- **📋 Générer rapport de mission** : Rapport professionnel avec KPI et recommandations
- **📄 Générer rapport technique** : Rapport détaillé Markdown
- **📊 Exporter données CSV** : Données brutes pour analyse

### 📱 Interface en Ligne de Commande

#### Commandes de base

```bash
# Analyser tous les boards
python trello_analyzer.py

# Analyser un board spécifique
python trello_analyzer.py --board "Mon Projet"

# Voir seulement les cartes en retard
python trello_analyzer.py --overdue

# Filtrer par membre assigné
python trello_analyzer.py --member "John Doe"

# Filtrer par statut/liste
python trello_analyzer.py --status "To Do" "In Progress"

# Générer un rapport Markdown
python trello_analyzer.py --report

# Combiner plusieurs filtres
python trello_analyzer.py --board "Projet Web" --overdue --report
```

### Options disponibles

| Option | Description | Exemple |
|--------|-------------|---------|
| `--board`, `-b` | Filtrer par nom de board | `--board "Marketing"` |
| `--status`, `-s` | Filtrer par statut/liste | `--status "To Do" "Done"` |
| `--member`, `-m` | Filtrer par membre | `--member "Alice"` |
| `--overdue`, `-o` | Cartes en retard uniquement | `--overdue` |
| `--report`, `-r` | Générer rapport Markdown | `--report` |

## 📊 Exemple de sortie

```
🚀 Démarrage de l'analyseur Trello...
============================================================
📋 Récupération des boards Trello...
✅ 3 boards trouvés

🔍 Analyse du board: Projet Web
   📝 12 cartes trouvées
🤖 Génération du résumé IA pour 12 cartes...

📊 Résumé pour 'Projet Web':
==================================================
## Résumé général du board
Le board "Projet Web" contient 12 tâches principalement 
axées sur le développement d'une application web...

## Tâches prioritaires
- Finaliser l'API REST (échéance: 15/12/2024)
- Tests d'intégration (assigné à: Alice)

## Points d'attention
- 2 cartes en retard nécessitent une attention immédiate
- Blocage potentiel sur la configuration serveur

## Recommandations
- Prioriser les tâches en retard
- Planifier une réunion d'équipe pour débloquer les issues
==================================================

✅ Analyse terminée pour 3 boards.
📄 Rapport sauvegardé dans trello_report_20241215_143022.md
```

## 📁 Structure du projet

```
trello-analyzer/
├── trello_analyzer.py      # Script principal
├── requirements.txt        # Dépendances Python
├── .env.example           # Template des variables d'environnement
├── .env                   # Vos clés API (à créer)
└── README.md              # Ce fichier
```

## 🔍 Architecture du code

### Classes principales

- **`TrelloAnalyzer`** : Classe principale qui gère :
  - Connexion aux APIs Trello et OpenAI
  - Récupération des données (boards, listes, cartes)
  - Filtrage et analyse des cartes
  - Génération de résumés IA
  - Export de rapports

### Fonctions clés

- `get_boards()` : Récupère tous les boards
- `get_cards(board_id)` : Récupère les cartes d'un board
- `filter_overdue_cards()` : Filtre les cartes en retard
- `summarize_cards()` : Génère un résumé IA
- `generate_report()` : Crée un rapport Markdown

## 🛠️ Dépannage

### Erreurs communes

1. **"Missing required environment variables"**
   - Vérifiez que votre fichier `.env` existe et contient toutes les clés

2. **"Trello API error: 401"**
   - Vérifiez vos clés API Trello
   - Assurez-vous que le token n'a pas expiré

3. **"Groq API error"**
   - Vérifiez votre clé Groq
   - Assurez-vous d'avoir accès aux modèles Llama

4. **"No boards found"**
   - Vérifiez que vous avez des boards dans votre compte Trello
   - Testez avec un filtre moins restrictif

## 🚀 Suggestions d'amélioration

### Fonctionnalités avancées possibles

1. **Export Excel** :
```python
import pandas as pd
# Ajouter une fonction pour exporter en Excel
```

2. **Bot Slack** :
```python
from slack_sdk import WebClient
# Intégrer l'envoi de rapports sur Slack
```

3. **Planification automatique** :
```python
import schedule
# Programmer des analyses automatiques
```

4. **Dashboard web** :
```python
import streamlit as st
# Créer une interface web interactive
```

5. **Notifications** :
```python
import smtplib
# Envoyer des alertes par email
```

### Améliorations techniques

- **Cache des données** : Éviter les appels API répétés
- **Gestion d'erreurs** : Retry automatique en cas d'échec
- **Logs détaillés** : Traçabilité complète des opérations
- **Tests unitaires** : Validation automatique du code
- **Configuration YAML** : Paramètres plus flexibles

## 📝 Licence

Ce projet est sous licence MIT. Vous êtes libre de l'utiliser et le modifier selon vos besoins.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :
- Signaler des bugs
- Proposer des améliorations
- Soumettre des pull requests

## 📞 Support

Pour toute question ou problème :
1. Vérifiez d'abord la section dépannage
2. Consultez la documentation des APIs Trello et Groq
3. Créez une issue sur le repository

---

**Bon analyse de vos boards Trello ! 🎉**
