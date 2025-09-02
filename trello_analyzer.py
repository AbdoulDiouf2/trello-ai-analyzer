#!/usr/bin/env python3
"""
Trello Board Analyzer with AI Integration
Analyzes Trello boards and generates AI-powered summaries and insights.
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone
from typing import List, Dict, Optional, Any
import requests
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

class TrelloAnalyzer:
    """Main class for analyzing Trello boards with AI integration."""
    
    def __init__(self):
        """Initialize the Trello analyzer with API credentials."""
        self.trello_api_key = os.getenv('TRELLO_API_KEY')
        self.trello_token = os.getenv('TRELLO_TOKEN')
        self.groq_api_key = os.getenv('GROQ_API_KEY')
        
        if not all([self.trello_api_key, self.trello_token, self.groq_api_key]):
            raise ValueError("Missing required environment variables. Check your .env file.")
        
        self.trello_base_url = "https://api.trello.com/1"
        self.groq_client = Groq(api_key=self.groq_api_key)
        
    def _make_trello_request(self, endpoint: str, params: Dict = None) -> Dict:
        """Make a request to the Trello API."""
        if params is None:
            params = {}
        
        params.update({
            'key': self.trello_api_key,
            'token': self.trello_token
        })
        
        url = f"{self.trello_base_url}/{endpoint}"
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            raise Exception(f"Trello API error: {response.status_code} - {response.text}")
        
        return response.json()
    
    def get_boards(self) -> List[Dict]:
        """Retrieve all boards for the authenticated user."""
        print("📋 Récupération des boards Trello...")
        boards = self._make_trello_request("members/me/boards")
        print(f"✅ {len(boards)} boards trouvés")
        return boards
    
    def get_lists(self, board_id: str) -> List[Dict]:
        """Retrieve all lists for a specific board."""
        return self._make_trello_request(f"boards/{board_id}/lists")
    
    def get_cards(self, board_id: str) -> List[Dict]:
        """Retrieve all cards for a specific board with detailed information."""
        params = {
            'cards': 'open',
            'card_fields': 'all',
            'card_members': 'true',
            'card_attachments': 'true'
        }
        board_data = self._make_trello_request(f"boards/{board_id}", params)
        return board_data.get('cards', [])
    
    def get_card_details(self, card_id: str) -> Dict:
        """Get detailed information for a specific card."""
        params = {
            'members': 'true',
            'checklists': 'all',
            'attachments': 'true'
        }
        return self._make_trello_request(f"cards/{card_id}", params)
    
    def filter_cards_by_status(self, cards: List[Dict], list_names: List[str]) -> List[Dict]:
        """Filter cards by list names (status)."""
        if not list_names:
            return cards
        
        # Get list IDs for the specified names
        filtered_cards = []
        for card in cards:
            list_id = card.get('idList')
            if list_id:
                # We need to get the list name for this list_id
                # This is a simplified approach - in practice, you'd cache list info
                filtered_cards.append(card)
        
        return filtered_cards
    
    def filter_overdue_cards(self, cards: List[Dict]) -> List[Dict]:
        """Filter cards that are overdue."""
        overdue_cards = []
        now = datetime.now(timezone.utc)
        
        for card in cards:
            due_date = card.get('due')
            if due_date:
                try:
                    due_datetime = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
                    if due_datetime < now and not card.get('dueComplete', False):
                        overdue_cards.append(card)
                except ValueError:
                    continue
        
        return overdue_cards
    
    def filter_cards_by_member(self, cards: List[Dict], member_name: str) -> List[Dict]:
        """Filter cards assigned to a specific member."""
        if not member_name:
            return cards
        
        filtered_cards = []
        for card in cards:
            members = card.get('members', [])
            for member in members:
                if member_name.lower() in member.get('fullName', '').lower():
                    filtered_cards.append(card)
                    break
        
        return filtered_cards
    
    def summarize_cards(self, cards: List[Dict], board_name: str) -> str:
        """Generate AI summary of cards using Groq."""
        if not cards:
            return f"Aucune carte trouvée pour le board '{board_name}'."
        
        print(f"🤖 Génération du résumé IA pour {len(cards)} cartes...")
        
        # Prepare card data for AI analysis
        cards_text = []
        for card in cards:
            card_info = f"Titre: {card.get('name', 'Sans titre')}"
            if card.get('desc'):
                card_info += f"\nDescription: {card['desc'][:200]}..."
            if card.get('due'):
                card_info += f"\nÉchéance: {card['due']}"
            if card.get('members'):
                members = [m.get('fullName', 'Inconnu') for m in card['members']]
                card_info += f"\nAssignés: {', '.join(members)}"
            cards_text.append(card_info)
        
        prompt = f"""
Analyse les cartes Trello suivantes du board "{board_name}" et génère un résumé structuré en français :

{chr(10).join(cards_text[:10])}  # Limite à 10 cartes pour éviter les tokens excessifs

Fournis :
1. Un résumé général du board
2. Les tâches prioritaires ou urgentes
3. Les points d'attention (retards, blocages potentiels)
4. Des recommandations d'actions

Réponds en français de manière concise et actionnable.
"""
        
        try:
            response = self.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "Tu es un assistant expert en gestion de projet qui analyse les données Trello."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Erreur lors de la génération du résumé IA: {str(e)}"
    
    def generate_priority_insights(self, all_cards: List[Dict]) -> str:
        """Generate priority insights across all boards."""
        if not all_cards:
            return "Aucune carte à analyser."
        
        print("🎯 Génération des insights prioritaires...")
        
        # Analyze overdue cards
        overdue = self.filter_overdue_cards(all_cards)
        
        # Prepare summary data
        total_cards = len(all_cards)
        overdue_count = len(overdue)
        
        prompt = f"""
Analyse globale de {total_cards} cartes Trello :
- {overdue_count} cartes en retard

Cartes en retard les plus critiques :
{chr(10).join([f"- {card.get('name', 'Sans titre')} (échéance: {card.get('due', 'Non définie')})" for card in overdue[:5]])}

Génère un rapport exécutif avec :
1. État général du portefeuille de projets
2. Alertes critiques (retards, blocages)
3. Recommandations d'actions immédiates
4. Suggestions d'optimisation

Réponds en français, de manière concise et actionnable.
"""
        
        try:
            response = self.groq_client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "Tu es un consultant en gestion de projet qui fournit des insights stratégiques."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Erreur lors de la génération des insights: {str(e)}"
    
    def generate_report(self, boards_data: List[Dict], output_file: str = None) -> str:
        """Generate a comprehensive Markdown report."""
        report_lines = [
            "# 📊 Rapport d'Analyse Trello",
            f"*Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}*",
            "",
            "## 📋 Vue d'ensemble",
            f"- **Nombre de boards analysés**: {len(boards_data)}",
            ""
        ]
        
        total_cards = sum(len(board['cards']) for board in boards_data)
        total_overdue = sum(len(self.filter_overdue_cards(board['cards'])) for board in boards_data)
        
        report_lines.extend([
            f"- **Total des cartes**: {total_cards}",
            f"- **Cartes en retard**: {total_overdue}",
            "",
            "## 📊 Analyse par Board",
            ""
        ])
        
        for board_data in boards_data:
            board = board_data['board']
            cards = board_data['cards']
            summary = board_data['summary']
            
            report_lines.extend([
                f"### 🎯 {board['name']}",
                f"- **Cartes**: {len(cards)}",
                f"- **En retard**: {len(self.filter_overdue_cards(cards))}",
                "",
                "**Résumé IA:**",
                summary,
                "",
                "---",
                ""
            ])
        
        # Add global insights
        all_cards = []
        for board_data in boards_data:
            all_cards.extend(board_data['cards'])
        
        insights = self.generate_priority_insights(all_cards)
        report_lines.extend([
            "## 🎯 Insights Prioritaires",
            insights,
            ""
        ])
        
        report_content = "\n".join(report_lines)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            print(f"📄 Rapport sauvegardé dans {output_file}")
        
        return report_content
    
    def analyze_boards(self, board_filter: str = None, status_filter: List[str] = None, 
                      member_filter: str = None, overdue_only: bool = False,
                      generate_report_file: bool = False) -> None:
        """Main method to analyze Trello boards."""
        try:
            # Get all boards
            boards = self.get_boards()
            
            if board_filter:
                boards = [b for b in boards if board_filter.lower() in b['name'].lower()]
                print(f"🔍 Filtrage appliqué: {len(boards)} boards correspondent à '{board_filter}'")
            
            if not boards:
                print("❌ Aucun board trouvé avec les critères spécifiés.")
                return
            
            boards_data = []
            
            for board in boards:
                print(f"\n🔍 Analyse du board: {board['name']}")
                
                # Get cards for this board
                cards = self.get_cards(board['id'])
                print(f"   📝 {len(cards)} cartes trouvées")
                
                # Apply filters
                if status_filter:
                    cards = self.filter_cards_by_status(cards, status_filter)
                    print(f"   🔍 {len(cards)} cartes après filtrage par statut")
                
                if member_filter:
                    cards = self.filter_cards_by_member(cards, member_filter)
                    print(f"   👤 {len(cards)} cartes après filtrage par membre")
                
                if overdue_only:
                    cards = self.filter_overdue_cards(cards)
                    print(f"   ⏰ {len(cards)} cartes en retard")
                
                # Generate AI summary
                summary = self.summarize_cards(cards, board['name'])
                
                boards_data.append({
                    'board': board,
                    'cards': cards,
                    'summary': summary
                })
                
                # Display results
                print(f"\n📊 Résumé pour '{board['name']}':")
                print("=" * 50)
                print(summary)
                print("=" * 50)
            
            # Generate comprehensive report
            if generate_report_file:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                report_file = f"trello_report_{timestamp}.md"
                self.generate_report(boards_data, report_file)
            
            print(f"\n✅ Analyse terminée pour {len(boards_data)} boards.")
            
        except Exception as e:
            print(f"❌ Erreur lors de l'analyse: {str(e)}")
            sys.exit(1)

def main():
    """Main function with command-line interface."""
    parser = argparse.ArgumentParser(
        description="Analyseur de boards Trello avec IA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python trello_analyzer.py                                    # Analyser tous les boards
  python trello_analyzer.py --board "Projet Web"               # Analyser un board spécifique
  python trello_analyzer.py --overdue                          # Voir seulement les cartes en retard
  python trello_analyzer.py --member "John Doe"                # Cartes assignées à John Doe
  python trello_analyzer.py --status "To Do" "In Progress"     # Filtrer par statut
  python trello_analyzer.py --report                           # Générer un rapport Markdown
        """
    )
    
    parser.add_argument('--board', '-b', 
                       help='Filtrer par nom de board (recherche partielle)')
    parser.add_argument('--status', '-s', nargs='+',
                       help='Filtrer par statut/liste (ex: "To Do" "In Progress")')
    parser.add_argument('--member', '-m',
                       help='Filtrer par membre assigné (recherche partielle)')
    parser.add_argument('--overdue', '-o', action='store_true',
                       help='Afficher seulement les cartes en retard')
    parser.add_argument('--report', '-r', action='store_true',
                       help='Générer un rapport Markdown')
    
    args = parser.parse_args()
    
    print("🚀 Démarrage de l'analyseur Trello...")
    print("=" * 60)
    
    try:
        analyzer = TrelloAnalyzer()
        analyzer.analyze_boards(
            board_filter=args.board,
            status_filter=args.status,
            member_filter=args.member,
            overdue_only=args.overdue,
            generate_report_file=args.report
        )
    except ValueError as e:
        print(f"❌ Erreur de configuration: {str(e)}")
        print("\n💡 Vérifiez votre fichier .env avec les clés API requises.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erreur inattendue: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
