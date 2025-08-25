// API service for communicating with the Flask backend
const API_BASE_URL = 'http://localhost:5000/api/sports';

class SportsAPI {
  async fetchTeams(sport) {
    try {
      const response = await fetch(`${API_BASE_URL}/teams/${sport}`);
      const data = await response.json();
      return data.success ? data.data : [];
    } catch (error) {
      console.error('Error fetching teams:', error);
      return [];
    }
  }

  async fetchLiveGames(sport = '') {
    try {
      const url = sport ? `${API_BASE_URL}/games/live?sport=${sport}` : `${API_BASE_URL}/games/live`;
      const response = await fetch(url);
      const data = await response.json();
      return data.success ? data.data : [];
    } catch (error) {
      console.error('Error fetching live games:', error);
      return [];
    }
  }

  async fetchOdds(gameId) {
    try {
      const response = await fetch(`${API_BASE_URL}/odds/${gameId}`);
      const data = await response.json();
      return data.success ? data.data : [];
    } catch (error) {
      console.error('Error fetching odds:', error);
      return [];
    }
  }

  async fetchPlayerProps(gameId) {
    try {
      const response = await fetch(`${API_BASE_URL}/player-props/${gameId}`);
      const data = await response.json();
      return data.success ? data.data : [];
    } catch (error) {
      console.error('Error fetching player props:', error);
      return [];
    }
  }

  async fetchMatchupAnalytics(homeTeam, awayTeam, sport = 'NFL') {
    try {
      const response = await fetch(`${API_BASE_URL}/analytics/matchup?home_team=${homeTeam}&away_team=${awayTeam}&sport=${sport}`);
      const data = await response.json();
      return data.success ? data.data : null;
    } catch (error) {
      console.error('Error fetching matchup analytics:', error);
      return null;
    }
  }

  async fetchOddsTrends(gameId, hours = 24) {
    try {
      const response = await fetch(`${API_BASE_URL}/trends/odds?game_id=${gameId}&hours=${hours}`);
      const data = await response.json();
      return data.success ? data.data : [];
    } catch (error) {
      console.error('Error fetching odds trends:', error);
      return [];
    }
  }

  async fetchTeamStats(homeTeam, awayTeam, sport = 'NFL') {
    try {
      const response = await fetch(`${API_BASE_URL}/stats/team-comparison?home_team=${homeTeam}&away_team=${awayTeam}&sport=${sport}`);
      const data = await response.json();
      return data.success ? data.data : [];
    } catch (error) {
      console.error('Error fetching team stats:', error);
      return [];
    }
  }

  async checkHealth() {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      const data = await response.json();
      return data.status === 'healthy';
    } catch (error) {
      console.error('Error checking API health:', error);
      return false;
    }
  }
}

export default new SportsAPI();

