#!/usr/bin/env python3
"""
Trello Dashboard - Interface Web Interactive
Interface Streamlit pour analyser et visualiser vos boards Trello avec l'IA.
"""

import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timezone
from trello_analyzer import TrelloAnalyzer

# Configuration de la page
st.set_page_config(
    page_title="🚀 Trello Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #0079bf, #026aa7);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #0079bf;
        color: #2d3748;
    }
    .metric-card h2 {
        color: #0079bf;
        font-size: 2rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .metric-card h3 {
        color: #4a5568;
        font-size: 1rem;
        margin: 0;
    }
    .overdue-card {
        background: #fff5f5;
        border-left: 4px solid #e53e3e;
        color: #2d3748;
    }
    .overdue-card h2 {
        color: #e53e3e;
        font-size: 2rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .overdue-card h3 {
        color: #4a5568;
        font-size: 1rem;
        margin: 0;
    }
    .success-card {
        background: #f0fff4;
        border-left: 4px solid #38a169;
        color: #2d3748;
    }
    .success-card h2 {
        color: #38a169;
        font-size: 2rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    .success-card h3 {
        color: #4a5568;
        font-size: 1rem;
        margin: 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300)  # Cache pendant 5 minutes
def load_trello_data():
    """Charge les données Trello avec mise en cache."""
    try:
        analyzer = TrelloAnalyzer()
        boards = analyzer.get_boards()
        
        all_data = []
        for board in boards:
            cards = analyzer.get_cards(board['id'])
            lists = analyzer.get_lists(board['id'])
            
            # Créer un mapping des listes
            list_mapping = {lst['id']: lst['name'] for lst in lists}
            
            for card in cards:
                card_data = {
                    'board_name': board['name'],
                    'board_id': board['id'],
                    'card_name': card['name'],
                    'card_id': card['id'],
                    'description': card.get('desc', ''),
                    'list_name': list_mapping.get(card['idList'], 'Inconnu'),
                    'due_date': card.get('due'),
                    'is_overdue': False,
                    'members': [m.get('fullName', '') for m in card.get('members', [])],
                    'labels': [l.get('name', '') for l in card.get('labels', [])],
                    'url': card.get('url', ''),
                    'last_activity': card.get('dateLastActivity')
                }
                
                # Calculer si en retard
                if card_data['due_date']:
                    try:
                        due_datetime = datetime.fromisoformat(card_data['due_date'].replace('Z', '+00:00'))
                        card_data['is_overdue'] = due_datetime < datetime.now(timezone.utc) and not card.get('dueComplete', False)
                    except:
                        pass
                
                all_data.append(card_data)
        
        return pd.DataFrame(all_data), boards
    except Exception as e:
        st.error(f"Erreur lors du chargement des données: {str(e)}")
        return pd.DataFrame(), []

def main():
    """Interface principale du dashboard."""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🚀 Trello Dashboard avec IA</h1>
        <p>Analysez et visualisez vos boards Trello en temps réel</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Vérification des variables d'environnement
    if not all([os.getenv('TRELLO_API_KEY'), os.getenv('TRELLO_TOKEN'), os.getenv('GROQ_API_KEY')]):
        st.error("⚠️ Variables d'environnement manquantes ! Vérifiez votre fichier .env")
        st.info("Configurez TRELLO_API_KEY, TRELLO_TOKEN et GROQ_API_KEY dans votre fichier .env")
        return
    
    # Chargement des données
    with st.spinner("🔄 Chargement des données Trello..."):
        df, boards = load_trello_data()
    
    if df.empty:
        st.warning("Aucune donnée Trello trouvée.")
        return
    
    # Sidebar - Filtres
    st.sidebar.header("🔍 Filtres")
    
    # Filtre par board
    selected_boards = st.sidebar.multiselect(
        "Sélectionner les boards",
        options=df['board_name'].unique(),
        default=df['board_name'].unique()
    )
    
    # Filtre par statut/liste
    selected_lists = st.sidebar.multiselect(
        "Filtrer par statut",
        options=df['list_name'].unique(),
        default=df['list_name'].unique()
    )
    
    # Filtre par membre
    all_members = []
    for members_list in df['members']:
        all_members.extend(members_list)
    unique_members = list(set([m for m in all_members if m]))
    
    selected_members = st.sidebar.multiselect(
        "Filtrer par membre",
        options=unique_members
    )
    
    # Filtre cartes en retard
    show_overdue_only = st.sidebar.checkbox("Cartes en retard uniquement")
    
    # Application des filtres
    filtered_df = df[df['board_name'].isin(selected_boards)]
    filtered_df = filtered_df[filtered_df['list_name'].isin(selected_lists)]
    
    if selected_members:
        filtered_df = filtered_df[filtered_df['members'].apply(
            lambda x: any(member in x for member in selected_members)
        )]
    
    if show_overdue_only:
        filtered_df = filtered_df[filtered_df['is_overdue'] == True]
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>📋 Total Boards</h3>
            <h2>{}</h2>
        </div>
        """.format(len(selected_boards)), unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>📝 Total Cartes</h3>
            <h2>{}</h2>
        </div>
        """.format(len(filtered_df)), unsafe_allow_html=True)
    
    with col3:
        overdue_count = len(filtered_df[filtered_df['is_overdue'] == True])
        card_class = "overdue-card" if overdue_count > 0 else "metric-card"
        st.markdown("""
        <div class="{}">
            <h3>⏰ En Retard</h3>
            <h2>{}</h2>
        </div>
        """.format(card_class, overdue_count), unsafe_allow_html=True)
    
    with col4:
        completed_count = len(filtered_df[filtered_df['list_name'].str.contains('Done|Terminé|Fini', case=False, na=False)])
        st.markdown("""
        <div class="success-card">
            <h3>✅ Terminées</h3>
            <h2>{}</h2>
        </div>
        """.format(completed_count), unsafe_allow_html=True)
    
    # Onglets principaux
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Vue d'ensemble", "🤖 Analyse IA", "📋 Détails des cartes", "📈 Statistiques"])
    
    with tab1:
        st.header("📊 Vue d'ensemble des boards")
        
        if not filtered_df.empty:
            # Graphique en barres - Cartes par board
            board_counts = filtered_df['board_name'].value_counts()
            fig_boards = px.bar(
                x=board_counts.index,
                y=board_counts.values,
                title="Nombre de cartes par board",
                labels={'x': 'Boards', 'y': 'Nombre de cartes'},
                color=board_counts.values,
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig_boards, use_container_width=True)
            
            # Graphique en secteurs - Répartition par statut
            col1, col2 = st.columns(2)
            
            with col1:
                status_counts = filtered_df['list_name'].value_counts()
                fig_status = px.pie(
                    values=status_counts.values,
                    names=status_counts.index,
                    title="Répartition par statut"
                )
                st.plotly_chart(fig_status, use_container_width=True)
            
            with col2:
                # Graphique temporel - Cartes par échéance
                df_with_due = filtered_df[filtered_df['due_date'].notna()].copy()
                if not df_with_due.empty:
                    df_with_due['due_date_parsed'] = pd.to_datetime(df_with_due['due_date'])
                    df_with_due['due_week'] = df_with_due['due_date_parsed'].dt.to_period('W')
                    
                    weekly_counts = df_with_due['due_week'].value_counts().sort_index()
                    fig_timeline = px.line(
                        x=weekly_counts.index.astype(str),
                        y=weekly_counts.values,
                        title="Échéances par semaine",
                        labels={'x': 'Semaine', 'y': 'Nombre de cartes'}
                    )
                    st.plotly_chart(fig_timeline, use_container_width=True)
    
    with tab2:
        st.header("🤖 Analyse IA des boards")
        
        if st.button("🚀 Générer l'analyse IA", type="primary"):
            analyzer = TrelloAnalyzer()
            
            with st.spinner("🤖 Génération des résumés IA en cours..."):
                for board_name in selected_boards:
                    board_cards = filtered_df[filtered_df['board_name'] == board_name]
                    
                    if not board_cards.empty:
                        st.subheader(f"📋 {board_name}")
                        
                        # Convertir DataFrame en format pour l'analyzer
                        cards_for_ai = []
                        for _, row in board_cards.iterrows():
                            cards_for_ai.append({
                                'name': row['card_name'],
                                'desc': row['description'],
                                'due': row['due_date'],
                                'members': [{'fullName': m} for m in row['members'] if m]
                            })
                        
                        summary = analyzer.summarize_cards(cards_for_ai, board_name)
                        st.markdown(f"**Résumé IA:**\n{summary}")
                        st.divider()
            
            # Insights globaux
            st.subheader("🎯 Insights Prioritaires")
            with st.spinner("🎯 Génération des insights globaux..."):
                all_cards_for_ai = []
                for _, row in filtered_df.iterrows():
                    all_cards_for_ai.append({
                        'name': row['card_name'],
                        'desc': row['description'],
                        'due': row['due_date'],
                        'members': [{'fullName': m} for m in row['members'] if m]
                    })
                
                insights = analyzer.generate_priority_insights(all_cards_for_ai)
                st.markdown(insights)
    
    with tab3:
        st.header("📋 Détails des cartes")
        
        # Tableau interactif
        if not filtered_df.empty:
            # Préparer les données pour l'affichage
            display_df = filtered_df.copy()
            display_df['Membres'] = display_df['members'].apply(lambda x: ', '.join(x) if x else 'Aucun')
            display_df['Labels'] = display_df['labels'].apply(lambda x: ', '.join(x) if x else 'Aucun')
            display_df['En retard'] = display_df['is_overdue'].apply(lambda x: '⚠️ Oui' if x else '✅ Non')
            
            # Colonnes à afficher
            columns_to_show = ['board_name', 'card_name', 'list_name', 'Membres', 'due_date', 'En retard']
            column_names = ['Board', 'Carte', 'Statut', 'Membres', 'Échéance', 'En retard']
            
            display_table = display_df[columns_to_show].copy()
            display_table.columns = column_names
            
            st.dataframe(
                display_table,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Carte": st.column_config.TextColumn("Carte", width="medium"),
                    "Board": st.column_config.TextColumn("Board", width="small"),
                    "Statut": st.column_config.TextColumn("Statut", width="small"),
                    "Échéance": st.column_config.DatetimeColumn("Échéance", width="small"),
                    "En retard": st.column_config.TextColumn("En retard", width="small")
                }
            )
            
            # Détails d'une carte sélectionnée
            st.subheader("🔍 Détails de carte")
            selected_card = st.selectbox(
                "Sélectionner une carte pour voir les détails",
                options=filtered_df['card_name'].tolist(),
                index=0 if not filtered_df.empty else None
            )
            
            if selected_card:
                card_details = filtered_df[filtered_df['card_name'] == selected_card].iloc[0]
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Titre:** {card_details['card_name']}")
                    st.markdown(f"**Board:** {card_details['board_name']}")
                    st.markdown(f"**Statut:** {card_details['list_name']}")
                    
                    if card_details['description']:
                        st.markdown(f"**Description:**\n{card_details['description']}")
                    
                    if card_details['url']:
                        st.markdown(f"**[🔗 Voir sur Trello]({card_details['url']})**")
                
                with col2:
                    if card_details['due_date']:
                        st.markdown(f"**Échéance:** {card_details['due_date']}")
                        if card_details['is_overdue']:
                            st.error("⚠️ En retard !")
                        else:
                            st.success("✅ Dans les temps")
                    
                    if card_details['members']:
                        st.markdown(f"**Membres:** {', '.join(card_details['members'])}")
                    
                    if card_details['labels']:
                        st.markdown(f"**Labels:** {', '.join(card_details['labels'])}")
    
    with tab4:
        st.header("📈 Statistiques avancées")
        
        if not filtered_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                # Graphique des cartes par membre
                member_data = []
                for _, row in filtered_df.iterrows():
                    for member in row['members']:
                        if member:
                            member_data.append({
                                'membre': member,
                                'board': row['board_name'],
                                'en_retard': row['is_overdue']
                            })
                
                if member_data:
                    member_df = pd.DataFrame(member_data)
                    member_counts = member_df['membre'].value_counts()
                    
                    fig_members = px.bar(
                        x=member_counts.values,
                        y=member_counts.index,
                        orientation='h',
                        title="Cartes assignées par membre",
                        labels={'x': 'Nombre de cartes', 'y': 'Membres'}
                    )
                    st.plotly_chart(fig_members, use_container_width=True)
            
            with col2:
                # Évolution temporelle
                df_activity = filtered_df[filtered_df['last_activity'].notna()].copy()
                if not df_activity.empty:
                    df_activity['activity_date'] = pd.to_datetime(df_activity['last_activity'])
                    df_activity['activity_day'] = df_activity['activity_date'].dt.date
                    
                    daily_activity = df_activity['activity_day'].value_counts().sort_index()
                    
                    fig_activity = px.line(
                        x=daily_activity.index,
                        y=daily_activity.values,
                        title="Activité quotidienne",
                        labels={'x': 'Date', 'y': 'Cartes modifiées'}
                    )
                    st.plotly_chart(fig_activity, use_container_width=True)
            
            # Heatmap des cartes par board et statut
            st.subheader("🔥 Heatmap Board × Statut")
            heatmap_data = filtered_df.groupby(['board_name', 'list_name']).size().reset_index(name='count')
            heatmap_pivot = heatmap_data.pivot(index='board_name', columns='list_name', values='count').fillna(0)
            
            fig_heatmap = px.imshow(
                heatmap_pivot,
                title="Répartition des cartes par board et statut",
                labels=dict(x="Statut", y="Board", color="Nombre de cartes"),
                aspect="auto"
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Section export
    st.sidebar.header("📥 Export")
    
    if st.sidebar.button("📋 Générer rapport de mission", type="primary"):
        with st.spinner("📋 Génération du rapport de mission..."):
            analyzer = TrelloAnalyzer()
            
            # Calculer les métriques clés
            total_cards = len(filtered_df)
            overdue_cards = len(filtered_df[filtered_df['is_overdue'] == True])
            completed_cards = len(filtered_df[filtered_df['list_name'].str.contains('Done|Terminé|Fini', case=False, na=False)])
            in_progress_cards = len(filtered_df[filtered_df['list_name'].str.contains('Progress|En cours|Doing', case=False, na=False)])
            
            # Calculer le taux de completion
            completion_rate = (completed_cards / total_cards * 100) if total_cards > 0 else 0
            overdue_rate = (overdue_cards / total_cards * 100) if total_cards > 0 else 0
            
            # Générer le rapport de mission
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            mission_report_file = f"rapport_mission_{timestamp}.md"
            
            # Template du rapport de mission
            mission_report = f"""# 📋 RAPPORT DE MISSION - ANALYSE TRELLO
*Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}*

---

## 🎯 RÉSUMÉ EXÉCUTIF

### Indicateurs Clés de Performance (KPI)
- **📊 Nombre total de projets analysés** : {len(selected_boards)}
- **📝 Nombre total de tâches** : {total_cards}
- **✅ Taux de completion** : {completion_rate:.1f}%
- **⚠️ Taux de retard** : {overdue_rate:.1f}%
- **🔄 Tâches en cours** : {in_progress_cards}

### État Général
{"🟢 **EXCELLENT** - Performance optimale" if overdue_rate < 10 and completion_rate > 70 else "🟡 **SATISFAISANT** - Quelques améliorations nécessaires" if overdue_rate < 25 else "🔴 **CRITIQUE** - Action immédiate requise"}

---

## 📊 ANALYSE DÉTAILLÉE PAR PROJET

"""
            
            # Analyse par board avec IA
            for board_name in selected_boards:
                board_cards = filtered_df[filtered_df['board_name'] == board_name]
                
                if not board_cards.empty:
                    board_total = len(board_cards)
                    board_overdue = len(board_cards[board_cards['is_overdue'] == True])
                    board_completed = len(board_cards[board_cards['list_name'].str.contains('Done|Terminé|Fini', case=False, na=False)])
                    board_completion_rate = (board_completed / board_total * 100) if board_total > 0 else 0
                    
                    mission_report += f"""### 🎯 {board_name}

**Métriques du projet :**
- Tâches totales : {board_total}
- Tâches terminées : {board_completed} ({board_completion_rate:.1f}%)
- Tâches en retard : {board_overdue}
- Statut : {"🟢 En bonne voie" if board_overdue < 3 and board_completion_rate > 50 else "🟡 Attention requise" if board_overdue < 6 else "🔴 Critique"}

"""
                    
                    # Générer analyse IA pour ce board
                    cards_for_ai = []
                    for _, row in board_cards.iterrows():
                        cards_for_ai.append({
                            'name': row['card_name'],
                            'desc': row['description'],
                            'due': row['due_date'],
                            'members': [{'fullName': m} for m in row['members'] if m]
                        })
                    
                    ai_analysis = analyzer.summarize_cards(cards_for_ai, board_name)
                    mission_report += f"**Analyse IA :**\n{ai_analysis}\n\n---\n\n"
            
            # Recommandations stratégiques avec IA
            mission_report += """## 🎯 RECOMMANDATIONS STRATÉGIQUES

"""
            
            # Générer recommandations globales avec IA
            all_cards_for_ai = []
            for _, row in filtered_df.iterrows():
                all_cards_for_ai.append({
                    'name': row['card_name'],
                    'desc': row['description'],
                    'due': row['due_date'],
                    'members': [{'fullName': m} for m in row['members'] if m]
                })
            
            strategic_insights = analyzer.generate_priority_insights(all_cards_for_ai)
            mission_report += f"{strategic_insights}\n\n"
            
            # Actions prioritaires
            mission_report += f"""## ⚡ ACTIONS PRIORITAIRES

### Immédiate (0-7 jours)
{"- Traiter les " + str(overdue_cards) + " tâches en retard" if overdue_cards > 0 else "- Maintenir le rythme actuel"}
- Réviser la planification des échéances
- Organiser des points d'équipe hebdomadaires

### Court terme (1-4 semaines)
- Optimiser la répartition des tâches
- Mettre en place des indicateurs de suivi
- Former l'équipe aux bonnes pratiques

### Moyen terme (1-3 mois)
- Automatiser les processus répétitifs
- Implémenter des outils de reporting
- Développer une culture de performance

---

## 📈 MÉTRIQUES DE PERFORMANCE

### Répartition par statut
"""
            
            # Ajouter statistiques détaillées
            status_stats = filtered_df['list_name'].value_counts()
            for status, count in status_stats.items():
                percentage = (count / total_cards * 100) if total_cards > 0 else 0
                mission_report += f"- **{status}** : {count} tâches ({percentage:.1f}%)\n"
            
            mission_report += f"""
### Analyse temporelle
- Période d'analyse : {datetime.now().strftime('%B %Y')}
- Prochaine révision recommandée : {(datetime.now().replace(day=1) + pd.DateOffset(months=1)).strftime('%B %Y')}

---

## 🔍 ANNEXES

### Méthodologie
- Source des données : API Trello
- Outil d'analyse : Intelligence Artificielle (Groq Llama)
- Fréquence recommandée : Hebdomadaire

### Définitions
- **Taux de completion** : Pourcentage de tâches marquées comme terminées
- **Taux de retard** : Pourcentage de tâches dépassant leur échéance
- **Tâches critiques** : Tâches en retard de plus de 7 jours

---

*Rapport généré automatiquement par le système d'analyse Trello*
*Pour toute question, contactez l'équipe de gestion de projet*
"""
            
            # Sauvegarder le rapport
            with open(mission_report_file, 'w', encoding='utf-8') as f:
                f.write(mission_report)
            
            st.success(f"✅ Rapport de mission généré : {mission_report_file}")
            
            # Afficher le rapport dans l'interface
            with st.expander("📋 Voir le rapport de mission complet"):
                st.markdown(mission_report)
            
            # Bouton de téléchargement
            st.download_button(
                label="⬇️ Télécharger le rapport de mission",
                data=mission_report,
                file_name=mission_report_file,
                mime="text/markdown"
            )
    
    if st.sidebar.button("📄 Générer rapport technique"):
        with st.spinner("📄 Génération du rapport..."):
            analyzer = TrelloAnalyzer()
            
            # Préparer les données pour le rapport
            boards_data = []
            for board_name in selected_boards:
                board_cards = filtered_df[filtered_df['board_name'] == board_name]
                
                if not board_cards.empty:
                    # Convertir pour l'analyzer
                    cards_for_ai = []
                    for _, row in board_cards.iterrows():
                        cards_for_ai.append({
                            'name': row['card_name'],
                            'desc': row['description'],
                            'due': row['due_date'],
                            'members': [{'fullName': m} for m in row['members'] if m]
                        })
                    
                    summary = analyzer.summarize_cards(cards_for_ai, board_name)
                    
                    boards_data.append({
                        'board': {'name': board_name},
                        'cards': cards_for_ai,
                        'summary': summary
                    })
            
            # Générer le rapport
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"trello_report_{timestamp}.md"
            report_content = analyzer.generate_report(boards_data, report_file)
            
            st.success(f"✅ Rapport généré : {report_file}")
            
            # Afficher le rapport dans l'interface
            with st.expander("📄 Voir le rapport généré"):
                st.markdown(report_content)
    
    if st.sidebar.button("📊 Exporter données CSV"):
        csv = filtered_df.to_csv(index=False)
        st.sidebar.download_button(
            label="⬇️ Télécharger CSV",
            data=csv,
            file_name=f"trello_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        🚀 Trello Dashboard - Propulsé par Groq AI | 
        <a href="https://console.groq.com" target="_blank">Groq Console</a> | 
        <a href="https://trello.com" target="_blank">Trello</a>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
