import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs.jsx'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'
import { TrendingUp, TrendingDown, Activity, DollarSign, Users, Target, Clock, Star, AlertCircle } from 'lucide-react'
import SportsAPI from './services/api.js'
import './App.css'

function App() {
  const [selectedSport, setSelectedSport] = useState('NFL')
  const [selectedHomeTeam, setSelectedHomeTeam] = useState('')
  const [selectedAwayTeam, setSelectedAwayTeam] = useState('')
  const [liveUpdates, setLiveUpdates] = useState(true)
  const [teams, setTeams] = useState([])
  const [liveGames, setLiveGames] = useState([])
  const [odds, setOdds] = useState([])
  const [playerProps, setPlayerProps] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [trendData, setTrendData] = useState([])
  const [statsData, setStatsData] = useState([])
  const [loading, setLoading] = useState(false)
  const [apiHealthy, setApiHealthy] = useState(true)

  // Load teams when sport changes
  useEffect(() => {
    const loadTeams = async () => {
      setLoading(true)
      try {
        const teamsData = await SportsAPI.fetchTeams(selectedSport)
        setTeams(teamsData)
      } catch (error) {
        console.error('Error loading teams:', error)
      } finally {
        setLoading(false)
      }
    }
    loadTeams()
  }, [selectedSport])

  // Load live games
  useEffect(() => {
    const loadLiveGames = async () => {
      try {
        const gamesData = await SportsAPI.fetchLiveGames(selectedSport)
        setLiveGames(gamesData)
      } catch (error) {
        console.error('Error loading live games:', error)
      }
    }
    loadLiveGames()
  }, [selectedSport])

  // Load odds and other data
  useEffect(() => {
    const loadOddsData = async () => {
      try {
        const oddsData = await SportsAPI.fetchOdds('1')
        setOdds(oddsData)
        
        const propsData = await SportsAPI.fetchPlayerProps('1')
        setPlayerProps(propsData)
        
        const trendsData = await SportsAPI.fetchOddsTrends('1', 6)
        setTrendData(trendsData)
      } catch (error) {
        console.error('Error loading odds data:', error)
      }
    }
    loadOddsData()
  }, [])

  // Load analytics when teams are selected
  useEffect(() => {
    const loadAnalytics = async () => {
      if (selectedHomeTeam && selectedAwayTeam) {
        try {
          const analyticsData = await SportsAPI.fetchMatchupAnalytics(selectedHomeTeam, selectedAwayTeam, selectedSport)
          setAnalytics(analyticsData)
          
          const statsData = await SportsAPI.fetchTeamStats(selectedHomeTeam, selectedAwayTeam, selectedSport)
          setStatsData(statsData)
        } catch (error) {
          console.error('Error loading analytics:', error)
        }
      }
    }
    loadAnalytics()
  }, [selectedHomeTeam, selectedAwayTeam, selectedSport])

  // Check API health
  useEffect(() => {
    const checkHealth = async () => {
      const healthy = await SportsAPI.checkHealth()
      setApiHealthy(healthy)
    }
    checkHealth()
  }, [])

  // Live updates
  useEffect(() => {
    if (liveUpdates) {
      const interval = setInterval(async () => {
        try {
          const gamesData = await SportsAPI.fetchLiveGames(selectedSport)
          setLiveGames(gamesData)
          
          if (selectedHomeTeam && selectedAwayTeam) {
            const oddsData = await SportsAPI.fetchOdds('1')
            setOdds(oddsData)
          }
        } catch (error) {
          console.error('Error updating live data:', error)
        }
      }, 30000) // Update every 30 seconds
      
      return () => clearInterval(interval)
    }
  }, [liveUpdates, selectedSport, selectedHomeTeam, selectedAwayTeam])

  const handleAnalyzeMatchup = async () => {
    if (selectedHomeTeam && selectedAwayTeam) {
      setLoading(true)
      try {
        const analyticsData = await SportsAPI.fetchMatchupAnalytics(selectedHomeTeam, selectedAwayTeam, selectedSport)
        setAnalytics(analyticsData)
        
        const statsData = await SportsAPI.fetchTeamStats(selectedHomeTeam, selectedAwayTeam, selectedSport)
        setStatsData(statsData)
      } catch (error) {
        console.error('Error analyzing matchup:', error)
      } finally {
        setLoading(false)
      }
    }
  }

  return (
    <div className="min-h-screen bg-slate-900 text-white">
      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700 p-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold text-blue-400">🏆 Sports Betting Pro</h1>
            <Badge variant="secondary" className={apiHealthy ? "bg-green-600 text-white" : "bg-red-600 text-white"}>
              <Activity className="w-3 h-3 mr-1" />
              {apiHealthy ? 'Live' : 'Offline'}
            </Badge>
          </div>
          <div className="flex items-center space-x-4">
            <Button
              variant={liveUpdates ? "default" : "outline"}
              size="sm"
              onClick={() => setLiveUpdates(!liveUpdates)}
            >
              <Clock className="w-4 h-4 mr-2" />
              Live Updates
            </Button>
          </div>
        </div>
      </header>

      {/* API Status Warning */}
      {!apiHealthy && (
        <div className="bg-red-900/50 border-b border-red-700 p-3">
          <div className="max-w-7xl mx-auto flex items-center">
            <AlertCircle className="w-5 h-5 mr-2 text-red-400" />
            <span className="text-red-200">API connection lost. Using cached data.</span>
          </div>
        </div>
      )}

      {/* Sport Selector */}
      <div className="bg-slate-800 border-b border-slate-700">
        <div className="max-w-7xl mx-auto">
          <Tabs value={selectedSport} onValueChange={setSelectedSport} className="w-full">
            <TabsList className="grid w-full grid-cols-3 bg-slate-700">
              <TabsTrigger value="NFL" className="data-[state=active]:bg-blue-600">
                🏈 NFL
              </TabsTrigger>
              <TabsTrigger value="NBA" className="data-[state=active]:bg-blue-600">
                🏀 NBA
              </TabsTrigger>
              <TabsTrigger value="MLB" className="data-[state=active]:bg-blue-600">
                ⚾ MLB
              </TabsTrigger>
            </TabsList>
          </Tabs>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto p-4 space-y-6">
        {/* Live Games Ticker */}
        <Card className="bg-slate-800 border-slate-700">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Activity className="w-5 h-5 mr-2 text-green-400" />
              Live Games
            </CardTitle>
          </CardHeader>
          <CardContent>
            {liveGames.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {liveGames.map((game) => (
                  <div key={game.id} className="bg-slate-700 p-4 rounded-lg">
                    <div className="flex justify-between items-center mb-2">
                      <Badge variant={game.status === 'Live' ? 'destructive' : game.status === 'Final' ? 'secondary' : 'outline'}>
                        {game.status}
                      </Badge>
                      {game.status === 'Live' && (
                        <span className="text-sm text-slate-400">{game.quarter} {game.time}</span>
                      )}
                      {game.status === 'Upcoming' && (
                        <span className="text-sm text-slate-400">{game.time}</span>
                      )}
                    </div>
                    <div className="space-y-1">
                      <div className="flex justify-between">
                        <span className="text-sm">{game.awayTeam}</span>
                        <span className="font-bold">{game.awayScore}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm">{game.homeTeam}</span>
                        <span className="font-bold">{game.homeScore}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center text-slate-400 py-8">
                {loading ? 'Loading games...' : 'No live games available'}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Team Selection and Analysis */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Team Selection */}
          <Card className="bg-slate-800 border-slate-700">
            <CardHeader>
              <CardTitle className="flex items-center">
                <Users className="w-5 h-5 mr-2 text-blue-400" />
                Select Teams
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium mb-2 block">Away Team</label>
                <Select value={selectedAwayTeam} onValueChange={setSelectedAwayTeam}>
                  <SelectTrigger className="bg-slate-700 border-slate-600">
                    <SelectValue placeholder="Select away team" />
                  </SelectTrigger>
                  <SelectContent className="bg-slate-700 border-slate-600">
                    {teams.map((team) => (
                      <SelectItem key={team.id} value={team.id} className="text-white hover:bg-slate-600">
                        {team.logo} {team.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <label className="text-sm font-medium mb-2 block">Home Team</label>
                <Select value={selectedHomeTeam} onValueChange={setSelectedHomeTeam}>
                  <SelectTrigger className="bg-slate-700 border-slate-600">
                    <SelectValue placeholder="Select home team" />
                  </SelectTrigger>
                  <SelectContent className="bg-slate-700 border-slate-600">
                    {teams.map((team) => (
                      <SelectItem key={team.id} value={team.id} className="text-white hover:bg-slate-600">
                        {team.logo} {team.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              {selectedHomeTeam && selectedAwayTeam && (
                <Button 
                  className="w-full bg-blue-600 hover:bg-blue-700" 
                  onClick={handleAnalyzeMatchup}
                  disabled={loading}
                >
                  <Target className="w-4 h-4 mr-2" />
                  {loading ? 'Analyzing...' : 'Analyze Matchup'}
                </Button>
              )}
            </CardContent>
          </Card>

          {/* Odds Comparison */}
          <Card className="bg-slate-800 border-slate-700">
            <CardHeader>
              <CardTitle className="flex items-center">
                <DollarSign className="w-5 h-5 mr-2 text-green-400" />
                Best Odds
              </CardTitle>
            </CardHeader>
            <CardContent>
              {odds.length > 0 ? (
                <div className="space-y-3">
                  {odds.map((odd, index) => (
                    <div key={index} className="bg-slate-700 p-3 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <span className="font-medium">{odd.sportsbook}</span>
                        <Badge variant="outline" className="text-xs">
                          Spread: {odd.spread}
                        </Badge>
                      </div>
                      <div className="grid grid-cols-2 gap-2 text-sm">
                        <div className="flex justify-between">
                          <span>Away:</span>
                          <span className={odd.awayOdds > 0 ? 'text-green-400' : 'text-red-400'}>
                            {odd.awayOdds > 0 ? '+' : ''}{odd.awayOdds}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span>Home:</span>
                          <span className={odd.homeOdds > 0 ? 'text-green-400' : 'text-red-400'}>
                            {odd.homeOdds > 0 ? '+' : ''}{odd.homeOdds}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center text-slate-400 py-8">
                  {loading ? 'Loading odds...' : 'Select teams to view odds'}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Betting Insights */}
          <Card className="bg-slate-800 border-slate-700">
            <CardHeader>
              <CardTitle className="flex items-center">
                <Star className="w-5 h-5 mr-2 text-yellow-400" />
                Expert Insights
              </CardTitle>
            </CardHeader>
            <CardContent>
              {analytics ? (
                <div className="space-y-4">
                  {analytics.recommended_bets?.map((bet, index) => (
                    <div key={index} className={`border p-3 rounded-lg ${
                      bet.confidence >= 80 ? 'bg-green-900/30 border-green-700' :
                      bet.confidence >= 60 ? 'bg-yellow-900/30 border-yellow-700' :
                      'bg-red-900/30 border-red-700'
                    }`}>
                      <div className="flex items-center mb-2">
                        {bet.confidence >= 80 ? (
                          <TrendingUp className="w-4 h-4 mr-2 text-green-400" />
                        ) : bet.confidence >= 60 ? (
                          <Activity className="w-4 h-4 mr-2 text-yellow-400" />
                        ) : (
                          <TrendingDown className="w-4 h-4 mr-2 text-red-400" />
                        )}
                        <span className={`font-medium ${
                          bet.confidence >= 80 ? 'text-green-400' :
                          bet.confidence >= 60 ? 'text-yellow-400' :
                          'text-red-400'
                        }`}>
                          {bet.confidence >= 80 ? 'High' : bet.confidence >= 60 ? 'Medium' : 'Low'} Confidence ({bet.confidence}%)
                        </span>
                      </div>
                      <p className="text-sm text-slate-300">{bet.reasoning}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center text-slate-400 py-8">
                  Select teams to view insights
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Charts and Analytics */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Odds Movement Chart */}
          <Card className="bg-slate-800 border-slate-700">
            <CardHeader>
              <CardTitle>Odds Movement</CardTitle>
            </CardHeader>
            <CardContent>
              {trendData.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={trendData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis dataKey="timestamp" stroke="#9CA3AF" />
                    <YAxis stroke="#9CA3AF" />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: '#374151', 
                        border: '1px solid #6B7280',
                        borderRadius: '8px'
                      }} 
                    />
                    <Line 
                      type="monotone" 
                      dataKey="home_ml" 
                      stroke="#3B82F6" 
                      strokeWidth={2}
                      dot={{ fill: '#3B82F6', strokeWidth: 2, r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-[300px] flex items-center justify-center text-slate-400">
                  No trend data available
                </div>
              )}
            </CardContent>
          </Card>

          {/* Team Stats Comparison */}
          <Card className="bg-slate-800 border-slate-700">
            <CardHeader>
              <CardTitle>Team Statistics</CardTitle>
            </CardHeader>
            <CardContent>
              {statsData.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={statsData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis dataKey="stat" stroke="#9CA3AF" />
                    <YAxis stroke="#9CA3AF" />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: '#374151', 
                        border: '1px solid #6B7280',
                        borderRadius: '8px'
                      }} 
                    />
                    <Bar dataKey="home" fill="#3B82F6" name="Home Team" />
                    <Bar dataKey="away" fill="#EF4444" name="Away Team" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="h-[300px] flex items-center justify-center text-slate-400">
                  Select teams to view statistics
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Player Props */}
        <Card className="bg-slate-800 border-slate-700">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Target className="w-5 h-5 mr-2 text-purple-400" />
              Player Props
            </CardTitle>
          </CardHeader>
          <CardContent>
            {playerProps.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {playerProps.map((prop, index) => (
                  <div key={index} className="bg-slate-700 p-4 rounded-lg">
                    <h4 className="font-medium mb-1">{prop.player}</h4>
                    <p className="text-sm text-slate-400 mb-2">{prop.prop}</p>
                    <div className="text-center mb-3">
                      <span className="text-lg font-bold">{prop.line}</span>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <Button size="sm" variant="outline" className="text-xs">
                        Over {prop.over > 0 ? '+' : ''}{prop.over}
                      </Button>
                      <Button size="sm" variant="outline" className="text-xs">
                        Under {prop.under > 0 ? '+' : ''}{prop.under}
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center text-slate-400 py-8">
                {loading ? 'Loading player props...' : 'No player props available'}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Footer */}
      <footer className="bg-slate-800 border-t border-slate-700 p-4 mt-8">
        <div className="max-w-7xl mx-auto text-center text-slate-400 text-sm">
          <p>Data provided by The Odds API & SportsDataIO | Last updated: {new Date().toLocaleTimeString()}</p>
          <p className="mt-1">⚠️ Please gamble responsibly. Must be 21+ to bet.</p>
        </div>
      </footer>
    </div>
  )
}

export default App

