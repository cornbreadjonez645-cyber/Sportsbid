from flask import Blueprint, jsonify, request
import json
import random
from datetime import datetime, timedelta
import math

predictions_bp = Blueprint('predictions', __name__)

class BettingPredictor:
    """Advanced betting prediction engine with statistical analysis"""
    
    def __init__(self):
        self.confidence_weights = {
            'recent_form': 0.25,
            'head_to_head': 0.20,
            'home_advantage': 0.15,
            'injuries': 0.15,
            'weather': 0.10,
            'public_betting': 0.10,
            'line_movement': 0.05
        }
    
    def calculate_team_strength(self, team_stats):
        """Calculate overall team strength score"""
        # Normalize stats to 0-100 scale
        offensive_rating = min(100, (team_stats.get('points_per_game', 20) / 35) * 100)
        defensive_rating = max(0, 100 - (team_stats.get('points_allowed', 25) / 35) * 100)
        turnover_rating = max(0, 100 - (team_stats.get('turnovers', 15) / 25) * 100)
        
        return (offensive_rating * 0.4 + defensive_rating * 0.4 + turnover_rating * 0.2)
    
    def analyze_recent_form(self, team_id, games=5):
        """Analyze team's recent performance"""
        # Mock recent form data - in real implementation, fetch from database
        recent_games = [
            {'result': 'W', 'margin': 7, 'opponent_strength': 75},
            {'result': 'W', 'margin': 14, 'opponent_strength': 82},
            {'result': 'L', 'margin': -3, 'opponent_strength': 88},
            {'result': 'W', 'margin': 10, 'opponent_strength': 70},
            {'result': 'W', 'margin': 21, 'opponent_strength': 65}
        ]
        
        wins = sum(1 for game in recent_games if game['result'] == 'W')
        avg_margin = sum(game['margin'] for game in recent_games) / len(recent_games)
        strength_of_schedule = sum(game['opponent_strength'] for game in recent_games) / len(recent_games)
        
        form_score = (wins / len(recent_games)) * 100
        margin_bonus = min(20, max(-20, avg_margin * 2))
        schedule_adjustment = (strength_of_schedule - 75) * 0.2
        
        return min(100, max(0, form_score + margin_bonus + schedule_adjustment))
    
    def calculate_spread_prediction(self, home_team, away_team, sport='NFL'):
        """Calculate predicted point spread"""
        # Mock team stats - in real implementation, fetch from database
        home_stats = {
            'points_per_game': random.uniform(20, 35),
            'points_allowed': random.uniform(18, 30),
            'turnovers': random.uniform(8, 20),
            'home_record': random.uniform(0.4, 0.8)
        }
        
        away_stats = {
            'points_per_game': random.uniform(20, 35),
            'points_allowed': random.uniform(18, 30),
            'turnovers': random.uniform(8, 20),
            'away_record': random.uniform(0.3, 0.7)
        }
        
        home_strength = self.calculate_team_strength(home_stats)
        away_strength = self.calculate_team_strength(away_stats)
        
        # Home field advantage (typically 2.5-3.5 points in NFL)
        home_advantage = 3.0 if sport == 'NFL' else 2.5 if sport == 'NBA' else 1.5
        
        # Recent form analysis
        home_form = self.analyze_recent_form(home_team)
        away_form = self.analyze_recent_form(away_team)
        
        # Calculate raw point differential
        strength_diff = (home_strength - away_strength) * 0.3
        form_diff = (home_form - away_form) * 0.15
        
        predicted_spread = strength_diff + form_diff + home_advantage
        
        return round(predicted_spread * 2) / 2  # Round to nearest 0.5
    
    def calculate_total_prediction(self, home_team, away_team, sport='NFL'):
        """Calculate predicted game total (over/under)"""
        # Mock offensive/defensive ratings
        home_offense = random.uniform(15, 40)
        home_defense = random.uniform(15, 35)
        away_offense = random.uniform(15, 40)
        away_defense = random.uniform(15, 35)
        
        # Calculate expected points
        home_expected = (home_offense + away_defense) / 2
        away_expected = (away_offense + home_defense) / 2
        
        total_expected = home_expected + away_expected
        
        # Adjust for sport-specific factors
        if sport == 'NFL':
            total_expected *= 1.0  # NFL games average ~45 points
        elif sport == 'NBA':
            total_expected *= 2.8  # NBA games average ~220 points
        elif sport == 'MLB':
            total_expected *= 0.4  # MLB games average ~9 runs
        
        return round(total_expected * 2) / 2
    
    def generate_confidence_score(self, prediction_type, factors):
        """Generate confidence score based on various factors"""
        base_confidence = 50
        
        # Adjust based on data quality and factors
        for factor, weight in self.confidence_weights.items():
            if factor in factors:
                factor_score = factors[factor]
                base_confidence += (factor_score - 50) * weight
        
        return min(95, max(5, round(base_confidence)))

@predictions_bp.route('/spread/<home_team>/<away_team>')
def predict_spread(home_team, away_team):
    """Predict point spread for a matchup"""
    try:
        sport = request.args.get('sport', 'NFL')
        predictor = BettingPredictor()
        
        predicted_spread = predictor.calculate_spread_prediction(home_team, away_team, sport)
        
        # Generate supporting factors
        factors = {
            'recent_form': random.uniform(40, 90),
            'head_to_head': random.uniform(30, 80),
            'home_advantage': 75,
            'injuries': random.uniform(50, 85),
            'weather': random.uniform(45, 75),
            'public_betting': random.uniform(30, 70)
        }
        
        confidence = predictor.generate_confidence_score('spread', factors)
        
        # Determine recommendation
        if abs(predicted_spread) >= 7:
            recommendation = 'strong'
        elif abs(predicted_spread) >= 3:
            recommendation = 'moderate'
        else:
            recommendation = 'weak'
        
        return jsonify({
            'success': True,
            'prediction': {
                'type': 'spread',
                'predicted_spread': predicted_spread,
                'confidence': confidence,
                'recommendation': recommendation,
                'factors': factors,
                'reasoning': f"Model predicts {home_team} by {abs(predicted_spread)} points" if predicted_spread > 0 else f"Model predicts {away_team} by {abs(predicted_spread)} points"
            },
            'matchup': f"{away_team} @ {home_team}",
            'sport': sport,
            'generated_at': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/total/<home_team>/<away_team>')
def predict_total(home_team, away_team):
    """Predict game total (over/under)"""
    try:
        sport = request.args.get('sport', 'NFL')
        predictor = BettingPredictor()
        
        predicted_total = predictor.calculate_total_prediction(home_team, away_team, sport)
        
        factors = {
            'offensive_efficiency': random.uniform(60, 90),
            'defensive_strength': random.uniform(40, 80),
            'pace_of_play': random.uniform(50, 85),
            'weather': random.uniform(45, 75),
            'recent_scoring': random.uniform(55, 85)
        }
        
        confidence = predictor.generate_confidence_score('total', factors)
        
        # Market comparison (mock current line)
        market_total = predicted_total + random.uniform(-3, 3)
        edge = predicted_total - market_total
        
        if abs(edge) >= 2:
            recommendation = 'strong'
        elif abs(edge) >= 1:
            recommendation = 'moderate'
        else:
            recommendation = 'weak'
        
        bet_direction = 'over' if edge > 0 else 'under'
        
        return jsonify({
            'success': True,
            'prediction': {
                'type': 'total',
                'predicted_total': predicted_total,
                'market_total': market_total,
                'edge': round(edge, 1),
                'confidence': confidence,
                'recommendation': recommendation,
                'bet_direction': bet_direction,
                'factors': factors,
                'reasoning': f"Model projects {predicted_total} total points, suggesting {bet_direction} the market line of {market_total}"
            },
            'matchup': f"{away_team} @ {home_team}",
            'sport': sport,
            'generated_at': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/player-prop/<player_name>')
def predict_player_prop(player_name):
    """Predict player prop performance"""
    try:
        prop_type = request.args.get('prop_type', 'passing_yards')
        sport = request.args.get('sport', 'NFL')
        
        # Mock player stats and projections
        player_projections = {
            'passing_yards': {
                'projection': random.uniform(220, 320),
                'market_line': random.uniform(240, 300),
                'factors': {
                    'recent_performance': random.uniform(60, 90),
                    'matchup_difficulty': random.uniform(40, 80),
                    'weather_conditions': random.uniform(50, 85),
                    'injury_status': random.uniform(70, 95)
                }
            },
            'rushing_yards': {
                'projection': random.uniform(60, 140),
                'market_line': random.uniform(70, 120),
                'factors': {
                    'recent_performance': random.uniform(55, 85),
                    'defensive_ranking': random.uniform(30, 90),
                    'game_script': random.uniform(40, 80),
                    'injury_status': random.uniform(75, 95)
                }
            },
            'receiving_yards': {
                'projection': random.uniform(40, 120),
                'market_line': random.uniform(50, 100),
                'factors': {
                    'target_share': random.uniform(60, 90),
                    'matchup_rating': random.uniform(45, 85),
                    'recent_form': random.uniform(50, 90),
                    'injury_status': random.uniform(80, 95)
                }
            }
        }
        
        prop_data = player_projections.get(prop_type, player_projections['passing_yards'])
        
        projection = prop_data['projection']
        market_line = prop_data['market_line']
        edge = projection - market_line
        
        predictor = BettingPredictor()
        confidence = predictor.generate_confidence_score('player_prop', prop_data['factors'])
        
        if abs(edge) >= 15:
            recommendation = 'strong'
        elif abs(edge) >= 8:
            recommendation = 'moderate'
        else:
            recommendation = 'weak'
        
        bet_direction = 'over' if edge > 0 else 'under'
        
        return jsonify({
            'success': True,
            'prediction': {
                'player': player_name,
                'prop_type': prop_type,
                'projection': round(projection, 1),
                'market_line': round(market_line, 1),
                'edge': round(edge, 1),
                'confidence': confidence,
                'recommendation': recommendation,
                'bet_direction': bet_direction,
                'factors': prop_data['factors'],
                'reasoning': f"Model projects {round(projection, 1)} {prop_type.replace('_', ' ')}, suggesting {bet_direction} the line of {round(market_line, 1)}"
            },
            'sport': sport,
            'generated_at': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/live-edge/<game_id>')
def calculate_live_edge(game_id):
    """Calculate live betting edges during games"""
    try:
        # Mock live game state
        game_state = {
            'quarter': random.choice(['1st', '2nd', '3rd', '4th']),
            'time_remaining': f"{random.randint(1, 15)}:{random.randint(10, 59)}",
            'home_score': random.randint(0, 35),
            'away_score': random.randint(0, 35),
            'possession': random.choice(['home', 'away']),
            'field_position': random.randint(20, 80)
        }
        
        # Calculate live win probability
        score_diff = game_state['home_score'] - game_state['away_score']
        time_factor = 1.0  # Simplified - would be more complex based on actual time
        
        # Base win probability on score differential
        if score_diff > 0:
            home_win_prob = 50 + min(45, score_diff * 3)
        else:
            home_win_prob = 50 - min(45, abs(score_diff) * 3)
        
        # Adjust for time remaining and possession
        if game_state['possession'] == 'home':
            home_win_prob += 2
        else:
            home_win_prob -= 2
        
        home_win_prob = max(5, min(95, home_win_prob))
        away_win_prob = 100 - home_win_prob
        
        # Mock current live odds
        live_odds = {
            'home_ml': -150 if home_win_prob > 60 else 120,
            'away_ml': 130 if home_win_prob > 60 else -140,
            'live_spread': round((home_win_prob - 50) * 0.2, 1),
            'live_total': game_state['home_score'] + game_state['away_score'] + random.uniform(20, 40)
        }
        
        # Calculate edges
        edges = []
        
        # Moneyline edge
        if home_win_prob > 65 and live_odds['home_ml'] > -200:
            edges.append({
                'bet_type': 'moneyline',
                'recommendation': 'home',
                'edge_percentage': round((home_win_prob - 60) * 0.5, 1),
                'confidence': 'high' if home_win_prob > 75 else 'medium'
            })
        elif away_win_prob > 65 and live_odds['away_ml'] > -200:
            edges.append({
                'bet_type': 'moneyline',
                'recommendation': 'away',
                'edge_percentage': round((away_win_prob - 60) * 0.5, 1),
                'confidence': 'high' if away_win_prob > 75 else 'medium'
            })
        
        return jsonify({
            'success': True,
            'game_state': game_state,
            'win_probabilities': {
                'home': round(home_win_prob, 1),
                'away': round(away_win_prob, 1)
            },
            'live_odds': live_odds,
            'edges': edges,
            'last_updated': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@predictions_bp.route('/model-performance')
def get_model_performance():
    """Get betting model performance statistics"""
    try:
        # Mock performance data
        performance = {
            'overall_record': {
                'wins': 156,
                'losses': 98,
                'pushes': 12,
                'win_percentage': 61.4,
                'roi': 8.7
            },
            'by_bet_type': {
                'spread': {'record': '45-32-2', 'roi': 6.2},
                'total': {'record': '38-28-4', 'roi': 4.8},
                'moneyline': {'record': '42-25-1', 'roi': 12.3},
                'player_props': {'record': '31-13-5', 'roi': 15.6}
            },
            'by_sport': {
                'NFL': {'record': '67-41-5', 'roi': 9.8},
                'NBA': {'record': '52-34-4', 'roi': 7.2},
                'MLB': {'record': '37-23-3', 'roi': 8.9}
            },
            'recent_form': {
                'last_10': '7-3-0',
                'last_30': '19-10-1',
                'current_streak': 'W4'
            },
            'confidence_breakdown': {
                'high_confidence': {'record': '34-12-1', 'roi': 18.4},
                'medium_confidence': {'record': '78-48-6', 'roi': 6.8},
                'low_confidence': {'record': '44-38-5', 'roi': 2.1}
            }
        }
        
        return jsonify({
            'success': True,
            'performance': performance,
            'last_updated': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

