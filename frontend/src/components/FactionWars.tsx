import { useFactionWarsTeams } from '../hooks/useTeams'
import { useChampions } from '../hooks/useChampions'
import ChampionCard from './ChampionCard'
import type { Champion } from '../types'

export default function FactionWars() {
  const { data: championsData } = useChampions()
  const { data, isLoading, error } = useFactionWarsTeams()

  const champions = championsData?.champions || []

  if (champions.length === 0) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-bold mb-4">No Champions Found</h2>
        <p className="text-gray-400">
          Load demo data or sync from Raid Toolkit in Settings first.
        </p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-500" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-900/20 border border-red-500 rounded-lg p-4">
        <p className="text-red-400">Error loading faction wars teams.</p>
      </div>
    )
  }

  const teams = data?.teams || {}

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">Faction Wars Teams</h2>

      {Object.keys(teams).length === 0 ? (
        <p className="text-gray-400">
          Not enough champions to form faction wars teams.
          You need at least 5 champions per faction.
        </p>
      ) : (
        <div className="space-y-8">
          {Object.entries(teams).map(([faction, team]) => (
            <div key={faction} className="bg-rsl-dark rounded-lg p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold text-rsl-gold">
                  {faction.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                </h3>
                <span className="text-gray-400">
                  Total Power: {team.slots
                    .filter(s => s.champion)
                    .reduce((sum, s) => {
                      const c = s.champion as Champion
                      const stats = c.total_stats
                      const power = Math.round(
                        stats.hp * 0.1 +
                        stats.attack * 1.0 +
                        stats.defense * 1.0 +
                        stats.speed * 5.0 +
                        stats.critical_rate * 10 +
                        stats.critical_damage * 5 +
                        stats.resistance * 2 +
                        stats.accuracy * 2
                      )
                      return sum + power
                    }, 0)
                    .toLocaleString()}
                </span>
              </div>

              <div className="grid grid-cols-5 gap-4">
                {team.slots.map(slot => (
                  <div key={slot.position}>
                    {slot.champion ? (
                      <ChampionCard champion={slot.champion as Champion} />
                    ) : (
                      <div className="border-2 border-dashed border-gray-600 rounded-lg p-4 h-full flex items-center justify-center text-gray-500">
                        Empty
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
