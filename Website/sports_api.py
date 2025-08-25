from flask import Blueprint, jsonify, request
import requests
import json
from datetime import datetime, timedelta
import os

sports_bp = Blueprint('sports', __name__)

# TheSportsDB API configuration
THESPORTSDB_BASE_URL = "https://www.thesportsdb.com/api/v1/json/123"

# League IDs for TheSportsDB
LEAGUE_IDS = {
    'NFL': '4391',
    'NBA': '4387',
    'MLB': '4424'
}

class TheSportsDBAPI:
    """Integration with TheSportsDB API"""
    
    def __init__(self):
        self.base_url = THESPORTSDB_BASE_URL
    
    def search_teams(self, league_name):
        """Get all teams for a specific league"""
        try:
            league_id = LEAGUE_IDS.get(league_name.upper())
            if not league_id:
                return []
            
            url = f"{self.base_url}/search_all_teams.php?l={league_name}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                teams = data.get('teams', [])
                
                # Transform to our format
                formatted_teams = []
                for team in teams:
                    formatted_teams.append({
                        'id': team.get('strTeamShort', team.get('strTeam', '')).lower().replace(' ', '_'),
                        'name': team.get('strTeam', ''),
                        'logo': self._get_team_emoji(team.get('strTeam', '')),
                        'city': team.get('strLocation', ''),
                        'thesportsdb_id': team.get('idTeam', ''),
                        'badge': team.get('strTeamBadge', ''),
                        'jersey': team.get('strTeamJersey', ''),
                        'stadium': team.get('strStadium', ''),
                        'description': team.get('strDescriptionEN', '')
                    })
                
                return formatted_teams
            
            return []
        except Exception as e:
            print(f"Error fetching teams from TheSportsDB: {e}")
            return []
    
    def get_team_details(self, team_id):
        """Get detailed information about a specific team"""
        try:
            url = f"{self.base_url}/lookupteam.php?id={team_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                teams = data.get('teams', [])
                if teams:
                    return teams[0]
            
            return None
        except Exception as e:
            print(f"Error fetching team details: {e}")
            return None
    
    def search_events_by_team(self, team_name, season=None):
        """Search for events/games by team name"""
        try:
            url = f"{self.base_url}/searchevents.php?e={team_name}"
            if season:
                url += f"&s={season}"
            
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('event', [])
            
            return []
        except Exception as e:
            print(f"Error searching events: {e}")
            return []
    
    def get_next_events(self, team_id, count=5):
        """Get next upcoming events for a team"""
        try:
            url = f"{self.base_url}/eventsnext.php?id={team_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                events = data.get('events', [])
                return events[:count]
            
            return []
        except Exception as e:
            print(f"Error fetching next events: {e}")
            return []
    
    def get_last_events(self, team_id, count=5):
        """Get last completed events for a team"""
        try:
            url = f"{self.base_url}/eventslast.php?id={team_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                events = data.get('results', [])
                return events[:count]
            
            return []
        except Exception as e:
            print(f"Error fetching last events: {e}")
            return []
    
    def search_players(self, team_name):
        """Search for players in a team"""
        try:
            url = f"{self.base_url}/searchplayers.php?t={team_name}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('player', [])
            
            return []
        except Exception as e:
            print(f"Error searching players: {e}")
            return []
    
    def _get_team_emoji(self, team_name):
        """Get emoji for team based on name"""
        emoji_map = {
            # NFL Teams
            'Buffalo Bills': '🏈', 'Miami Dolphins': '🐬', 'New England Patriots': '🏈', 'New York Jets': '✈️',
            'Baltimore Ravens': '🐦', 'Cincinnati Bengals': '🐅', 'Cleveland Browns': '🟤', 'Pittsburgh Steelers': '⚫',
            'Houston Texans': '🤠', 'Indianapolis Colts': '🐎', 'Jacksonville Jaguars': '🐆', 'Tennessee Titans': '⚡',
            'Denver Broncos': '🐴', 'Kansas City Chiefs': '🔴', 'Las Vegas Raiders': '⚫', 'Los Angeles Chargers': '⚡',
            'Dallas Cowboys': '⭐', 'New York Giants': '🔵', 'Philadelphia Eagles': '🦅', 'Washington Commanders': '🟡',
            'Chicago Bears': '🐻', 'Detroit Lions': '🦁', 'Green Bay Packers': '🟢', 'Minnesota Vikings': '🟣',
            'Atlanta Falcons': '🦅', 'Carolina Panthers': '🐾', 'New Orleans Saints': '⚜️', 'Tampa Bay Buccaneers': '🏴‍☠️',
            'Arizona Cardinals': '🔴', 'Los Angeles Rams': '🐏', 'San Francisco 49ers': '🔴', 'Seattle Seahawks': '🦅',
            
            # NBA Teams
            'Boston Celtics': '🍀', 'Brooklyn Nets': '🕸️', 'New York Knicks': '🟠', 'Philadelphia 76ers': '🔵',
            'Toronto Raptors': '🦖', 'Chicago Bulls': '🐂', 'Cleveland Cavaliers': '⚔️', 'Detroit Pistons': '🔧',
            'Indiana Pacers': '🏃', 'Milwaukee Bucks': '🦌', 'Atlanta Hawks': '🦅', 'Charlotte Hornets': '🐝',
            'Miami Heat': '🔥', 'Orlando Magic': '✨', 'Washington Wizards': '🧙', 'Denver Nuggets': '⛰️',
            'Minnesota Timberwolves': '🐺', 'Oklahoma City Thunder': '⚡', 'Portland Trail Blazers': '🔥',
            'Utah Jazz': '🎵', 'Golden State Warriors': '🌉', 'LA Clippers': '📎', 'Los Angeles Lakers': '💜',
            'Phoenix Suns': '☀️', 'Sacramento Kings': '👑', 'Dallas Mavericks': '🐎', 'Houston Rockets': '🚀',
            'Memphis Grizzlies': '🐻', 'New Orleans Pelicans': '🦢', 'San Antonio Spurs': '⚫',
            
            # MLB Teams
            'Boston Red Sox': '🧦', 'New York Yankees': '🎩', 'Tampa Bay Rays': '☀️', 'Toronto Blue Jays': '🐦',
            'Baltimore Orioles': '🐦', 'Chicago White Sox': '⚫', 'Cleveland Guardians': '🛡️', 'Detroit Tigers': '🐅',
            'Kansas City Royals': '👑', 'Minnesota Twins': '👯', 'Houston Astros': '⭐', 'Los Angeles Angels': '😇',
            'Oakland Athletics': '🟢', 'Seattle Mariners': '⚓', 'Texas Rangers': '🤠', 'Atlanta Braves': '🪓',
            'Miami Marlins': '🐠', 'New York Mets': '🟠', 'Philadelphia Phillies': '🔔', 'Washington Nationals': '🏛️',
            'Chicago Cubs': '🐻', 'Cincinnati Reds': '🔴', 'Milwaukee Brewers': '🍺', 'Pittsburgh Pirates': '🏴‍☠️',
            'St. Louis Cardinals': '🐦', 'Arizona Diamondbacks': '🐍', 'Colorado Rockies': '⛰️',
            'Los Angeles Dodgers': '🔵', 'San Diego Padres': '🟤', 'San Francisco Giants': '🧡'
        }
        return emoji_map.get(team_name, '🏆')

# Initialize TheSportsDB API
thesportsdb_api = TheSportsDBAPI()

# Mock live games data (since TheSportsDB free tier doesn't have live scores)
MOCK_LIVE_GAMES = [
    {
        'id': 1,
        'sport': 'NFL',
        'homeTeam': 'Kansas City Chiefs',
        'awayTeam': 'Buffalo Bills',
        'homeScore': 21,
        'awayScore': 17,
        'status': 'Live',
        'quarter': '3rd',
        'time': '8:42',
        'commence_time': datetime.now().isoformat()
    },
    {
        'id': 2,
        'sport': 'NFL',
        'homeTeam': 'Dallas Cowboys',
        'awayTeam': 'Philadelphia Eagles',
        'homeScore': 14,
        'awayScore': 10,
        'status': 'Live',
        'quarter': '2nd',
        'time': '12:15',
        'commence_time': datetime.now().isoformat()
    },
    {
        'id': 3,
        'sport': 'NBA',
        'homeTeam': 'Los Angeles Lakers',
        'awayTeam': 'Boston Celtics',
        'homeScore': 98,
        'awayScore': 102,
        'status': 'Final',
        'quarter': 'Final',
        'time': '',
        'commence_time': (datetime.now() - timedelta(hours=2)).isoformat()
    },
    {
        'id': 4,
        'sport': 'MLB',
        'homeTeam': 'New York Yankees',
        'awayTeam': 'Houston Astros',
        'homeScore': 0,
        'awayScore': 0,
        'status': 'Upcoming',
        'quarter': '',
        'time': '7:05 PM',
        'commence_time': (datetime.now() + timedelta(hours=2)).isoformat()
    }
]

# Mock odds data
MOCK_ODDS = [
    {'sportsbook': 'FanDuel', 'homeOdds': -110, 'awayOdds': -110, 'spread': -3.5, 'total': 47.5},
    {'sportsbook': 'DraftKings', 'homeOdds': -115, 'awayOdds': -105, 'spread': -3.5, 'total': 47.0},
    {'sportsbook': 'BetMGM', 'homeOdds': -108, 'awayOdds': -112, 'spread': -3.0, 'total': 47.5},
    {'sportsbook': 'Caesars', 'homeOdds': -110, 'awayOdds': -110, 'spread': -3.5, 'total': 48.0}
]

# Mock player props
MOCK_PLAYER_PROPS = [
    {'player': 'Patrick Mahomes', 'prop': 'Passing Yards', 'line': 275.5, 'over': -110, 'under': -110},
    {'player': 'Josh Allen', 'prop': 'Passing TDs', 'line': 1.5, 'over': -120, 'under': 100},
    {'player': 'Travis Kelce', 'prop': 'Receiving Yards', 'line': 65.5, 'over': -105, 'under': -115},
    {'player': 'Stefon Diggs', 'prop': 'Receptions', 'line': 5.5, 'over': -110, 'under': -110}
]

@sports_bp.route('/teams/<sport>')
def get_teams(sport):
    """Get all teams for a specific sport using TheSportsDB"""
    try:
        # First try to get from TheSportsDB
        teams = thesportsdb_api.search_teams(sport)
        
        if teams:
            return jsonify({
                'success': True,
                'data': teams,
                'count': len(teams),
                'source': 'TheSportsDB'
            })
        
        # Fallback to mock data if API fails
        mock_teams = {
            'NFL': [
                {'id': 'buf', 'name': 'Buffalo Bills', 'logo': '🏈', 'city': 'Buffalo'},
                {'id': 'mia', 'name': 'Miami Dolphins', 'logo': '🐬', 'city': 'Miami'},
                {'id': 'ne', 'name': 'New England Patriots', 'logo': '🏈', 'city': 'New England'},
                {'id': 'nyj', 'name': 'New York Jets', 'logo': '✈️', 'city': 'New York'},
                {'id': 'bal', 'name': 'Baltimore Ravens', 'logo': '🐦', 'city': 'Baltimore'},
                {'id': 'cin', 'name': 'Cincinnati Bengals', 'logo': '🐅', 'city': 'Cincinnati'},
                {'id': 'cle', 'name': 'Cleveland Browns', 'logo': '🟤', 'city': 'Cleveland'},
                {'id': 'pit', 'name': 'Pittsburgh Steelers', 'logo': '⚫', 'city': 'Pittsburgh'},
                {'id': 'hou', 'name': 'Houston Texans', 'logo': '🤠', 'city': 'Houston'},
                {'id': 'ind', 'name': 'Indianapolis Colts', 'logo': '🐎', 'city': 'Indianapolis'},
                {'id': 'jax', 'name': 'Jacksonville Jaguars', 'logo': '🐆', 'city': 'Jacksonville'},
                {'id': 'ten', 'name': 'Tennessee Titans', 'logo': '⚡', 'city': 'Tennessee'},
                {'id': 'den', 'name': 'Denver Broncos', 'logo': '🐴', 'city': 'Denver'},
                {'id': 'kc', 'name': 'Kansas City Chiefs', 'logo': '🔴', 'city': 'Kansas City'},
                {'id': 'lv', 'name': 'Las Vegas Raiders', 'logo': '⚫', 'city': 'Las Vegas'},
                {'id': 'lac', 'name': 'Los Angeles Chargers', 'logo': '⚡', 'city': 'Los Angeles'},
                {'id': 'dal', 'name': 'Dallas Cowboys', 'logo': '⭐', 'city': 'Dallas'},
                {'id': 'nyg', 'name': 'New York Giants', 'logo': '🔵', 'city': 'New York'},
                {'id': 'phi', 'name': 'Philadelphia Eagles', 'logo': '🦅', 'city': 'Philadelphia'},
                {'id': 'was', 'name': 'Washington Commanders', 'logo': '🟡', 'city': 'Washington'},
                {'id': 'chi', 'name': 'Chicago Bears', 'logo': '🐻', 'city': 'Chicago'},
                {'id': 'det', 'name': 'Detroit Lions', 'logo': '🦁', 'city': 'Detroit'},
                {'id': 'gb', 'name': 'Green Bay Packers', 'logo': '🟢', 'city': 'Green Bay'},
                {'id': 'min', 'name': 'Minnesota Vikings', 'logo': '🟣', 'city': 'Minnesota'},
                {'id': 'atl', 'name': 'Atlanta Falcons', 'logo': '🦅', 'city': 'Atlanta'},
                {'id': 'car', 'name': 'Carolina Panthers', 'logo': '🐾', 'city': 'Carolina'},
                {'id': 'no', 'name': 'New Orleans Saints', 'logo': '⚜️', 'city': 'New Orleans'},
                {'id': 'tb', 'name': 'Tampa Bay Buccaneers', 'logo': '🏴‍☠️', 'city': 'Tampa Bay'},
                {'id': 'ari', 'name': 'Arizona Cardinals', 'logo': '🔴', 'city': 'Arizona'},
                {'id': 'la', 'name': 'Los Angeles Rams', 'logo': '🐏', 'city': 'Los Angeles'},
                {'id': 'sf', 'name': 'San Francisco 49ers', 'logo': '🔴', 'city': 'San Francisco'},
                {'id': 'sea', 'name': 'Seattle Seahawks', 'logo': '🦅', 'city': 'Seattle'}
            ]
        }
        
        fallback_teams = mock_teams.get(sport.upper(), [])
        return jsonify({
            'success': True,
            'data': fallback_teams,
            'count': len(fallback_teams),
            'source': 'Fallback'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/games/live')
def get_live_games():
    """Get all live games across all sports"""
    try:
        sport_filter = request.args.get('sport', '').upper()
        games = MOCK_LIVE_GAMES
        
        if sport_filter:
            games = [game for game in games if game['sport'] == sport_filter]
        
        return jsonify({
            'success': True,
            'data': games,
            'count': len(games),
            'last_updated': datetime.now().isoformat(),
            'source': 'Mock Data (Live scores require premium API)'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/team/<team_id>/details')
def get_team_details(team_id):
    """Get detailed team information from TheSportsDB"""
    try:
        team_details = thesportsdb_api.get_team_details(team_id)
        
        if team_details:
            return jsonify({
                'success': True,
                'data': team_details,
                'source': 'TheSportsDB'
            })
        
        return jsonify({
            'success': False,
            'error': 'Team not found'
        }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/team/<team_id>/events/next')
def get_team_next_events(team_id):
    """Get next events for a team"""
    try:
        count = int(request.args.get('count', 5))
        events = thesportsdb_api.get_next_events(team_id, count)
        
        return jsonify({
            'success': True,
            'data': events,
            'count': len(events),
            'source': 'TheSportsDB'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/team/<team_id>/events/last')
def get_team_last_events(team_id):
    """Get last events for a team"""
    try:
        count = int(request.args.get('count', 5))
        events = thesportsdb_api.get_last_events(team_id, count)
        
        return jsonify({
            'success': True,
            'data': events,
            'count': len(events),
            'source': 'TheSportsDB'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/team/<team_name>/players')
def get_team_players(team_name):
    """Get players for a team"""
    try:
        players = thesportsdb_api.search_players(team_name)
        
        return jsonify({
            'success': True,
            'data': players,
            'count': len(players),
            'source': 'TheSportsDB'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/odds/<game_id>')
def get_odds(game_id):
    """Get odds for a specific game"""
    try:
        # Mock odds data since TheSportsDB doesn't provide betting odds
        return jsonify({
            'success': True,
            'data': MOCK_ODDS,
            'game_id': game_id,
            'last_updated': datetime.now().isoformat(),
            'source': 'Mock Data (Betting odds require specialized API)'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/player-props/<game_id>')
def get_player_props(game_id):
    """Get player props for a specific game"""
    try:
        return jsonify({
            'success': True,
            'data': MOCK_PLAYER_PROPS,
            'game_id': game_id,
            'last_updated': datetime.now().isoformat(),
            'source': 'Mock Data (Player props require specialized API)'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/analytics/matchup')
def get_matchup_analytics():
    """Get betting analytics for team matchup"""
    try:
        home_team = request.args.get('home_team')
        away_team = request.args.get('away_team')
        sport = request.args.get('sport', 'NFL')
        
        if not home_team or not away_team:
            return jsonify({
                'success': False,
                'error': 'Both home_team and away_team parameters are required'
            }), 400
        
        # Mock analytics data
        analytics = {
            'confidence_level': 'high',
            'recommended_bets': [
                {
                    'type': 'spread',
                    'recommendation': 'home',
                    'confidence': 85,
                    'reasoning': 'Home team has covered the spread in 8 of last 10 games'
                },
                {
                    'type': 'total',
                    'recommendation': 'over',
                    'confidence': 72,
                    'reasoning': 'Over/Under trending towards Over based on weather conditions'
                }
            ],
            'key_factors': [
                'Home field advantage',
                'Recent form',
                'Head-to-head record',
                'Injury reports'
            ],
            'historical_data': {
                'head_to_head': {'home_wins': 6, 'away_wins': 4, 'last_10': '6-4'},
                'home_team_form': {'wins': 8, 'losses': 2, 'last_10': '8-2'},
                'away_team_form': {'wins': 7, 'losses': 3, 'last_10': '7-3'}
            }
        }
        
        return jsonify({
            'success': True,
            'data': analytics,
            'matchup': f"{away_team} @ {home_team}",
            'sport': sport,
            'generated_at': datetime.now().isoformat(),
            'source': 'Mock Analytics Engine'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/trends/odds')
def get_odds_trends():
    """Get odds movement trends"""
    try:
        game_id = request.args.get('game_id')
        hours = int(request.args.get('hours', 24))
        
        # Mock trend data
        trends = []
        base_time = datetime.now() - timedelta(hours=hours)
        
        for i in range(hours):
            trends.append({
                'timestamp': (base_time + timedelta(hours=i)).isoformat(),
                'spread': -3.5 + (i * 0.1),
                'total': 47.5 + (i * 0.05),
                'home_ml': -110 + (i * 2),
                'away_ml': -110 - (i * 2)
            })
        
        return jsonify({
            'success': True,
            'data': trends,
            'game_id': game_id,
            'period': f"{hours} hours",
            'generated_at': datetime.now().isoformat(),
            'source': 'Mock Trends Data'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sports_bp.route('/stats/team-comparison')
def get_team_stats():
    """Get team statistics comparison"""
    try:
        home_team = request.args.get('home_team')
        away_team = request.args.get('away_team')
        sport = request.args.get('sport', 'NFL')
        
        if not home_team or not away_team:
            return jsonify({
                'success': False,
                'error': 'Both home_team and away_team parameters are required'
            }), 400
        
        # Mock team stats
        stats = [
            {'stat': 'Wins', 'home': 12, 'away': 10},
            {'stat': 'Points/Game', 'home': 28.5, 'away': 24.2},
            {'stat': 'Yards/Game', 'home': 385, 'away': 342},
            {'stat': 'Turnovers', 'home': 8, 'away': 12}
        ]
        
        return jsonify({
            'success': True,
            'data': stats,
            'home_team': home_team,
            'away_team': away_team,
            'sport': sport,
            'season': '2024',
            'generated_at': datetime.now().isoformat(),
            'source': 'Mock Statistics'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Health check endpoint
@sports_bp.route('/health')
def health_check():
    """API health check"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'integrations': {
            'thesportsdb': 'active',
            'mock_data': 'active'
        }
    })

