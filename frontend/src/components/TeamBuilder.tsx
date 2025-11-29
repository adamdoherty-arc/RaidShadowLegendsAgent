import { useState } from 'react'
import { Wand2, Save, Trash2 } from 'lucide-react'
import { useChampions } from '../hooks/useChampions'
import { useSuggestOptions, useSuggestTeam, useTeams, useCreateTeam, useDeleteTeam } from '../hooks/useTeams'
import ChampionCard from './ChampionCard'
import type { Champion, Team, ContentType } from '../types'

export default function TeamBuilder() {
  const { data: championsData } = useChampions()
  const { data: options } = useSuggestOptions()
  const { data: teamsData } = useTeams()
  const suggestTeam = useSuggestTeam()
  const createTeam = useCreateTeam()
  const deleteTeam = useDeleteTeam()

  const [selectedContentType, setSelectedContentType] = useState('dragon')
  const [currentTeam, setCurrentTeam] = useState<Team | null>(null)
  const [teamName, setTeamName] = useState('')

  const champions = championsData?.champions || []
  const savedTeams = teamsData?.teams || []
  const contentTypes = options?.content_types || []

  const handleSuggest = async () => {
    const result = await suggestTeam.mutateAsync({
      content_type: selectedContentType,
    })
    setCurrentTeam(result)
    setTeamName(result.name)
  }

  const handleSaveTeam = async () => {
    if (!currentTeam || !teamName) return

    await createTeam.mutateAsync({
      ...currentTeam,
      id: `team-${Date.now()}`,
      name: teamName,
    })

    setCurrentTeam(null)
    setTeamName('')
  }

  const handleDeleteTeam = async (teamId: string) => {
    await deleteTeam.mutateAsync(teamId)
  }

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

  return (
    <div className="space-y-8">
      {/* Team Suggestion */}
      <section className="bg-rsl-dark rounded-lg p-6">
        <h2 className="text-xl font-bold mb-4">Auto-Suggest Team</h2>

        <div className="flex flex-wrap gap-4 mb-6">
          <select
            value={selectedContentType}
            onChange={e => setSelectedContentType(e.target.value)}
            className="bg-rsl-darker border border-gray-700 rounded-lg px-4 py-2 text-white"
          >
            {contentTypes.map((ct: ContentType) => (
              <option key={ct.value} value={ct.value}>
                {ct.label} (SPD: {ct.min_speed}+)
              </option>
            ))}
          </select>

          <button
            onClick={handleSuggest}
            disabled={suggestTeam.isPending}
            className="flex items-center gap-2 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-600 px-6 py-2 rounded-lg font-medium transition-colors"
          >
            <Wand2 size={18} />
            {suggestTeam.isPending ? 'Generating...' : 'Suggest Team'}
          </button>
        </div>

        {/* Current Team */}
        {currentTeam && (
          <div className="border border-purple-700 rounded-lg p-4">
            <div className="flex items-center justify-between mb-4">
              <input
                type="text"
                value={teamName}
                onChange={e => setTeamName(e.target.value)}
                placeholder="Team name..."
                className="bg-transparent border-b border-gray-600 px-2 py-1 text-lg font-bold focus:outline-none focus:border-purple-500"
              />
              <button
                onClick={handleSaveTeam}
                disabled={!teamName || createTeam.isPending}
                className="flex items-center gap-2 bg-green-600 hover:bg-green-700 disabled:bg-gray-600 px-4 py-2 rounded-lg text-sm transition-colors"
              >
                <Save size={16} />
                Save Team
              </button>
            </div>

            <div className="grid grid-cols-5 gap-4">
              {currentTeam.slots.map(slot => (
                <div key={slot.position}>
                  {slot.champion ? (
                    <ChampionCard champion={slot.champion as Champion} />
                  ) : (
                    <div className="border-2 border-dashed border-gray-600 rounded-lg p-4 h-full flex items-center justify-center text-gray-500">
                      Empty Slot
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* Saved Teams */}
      <section>
        <h2 className="text-xl font-bold mb-4">Saved Teams</h2>

        {savedTeams.length === 0 ? (
          <p className="text-gray-400">No saved teams yet. Generate and save a team above.</p>
        ) : (
          <div className="space-y-4">
            {savedTeams.map(team => (
              <div
                key={team.id}
                className="bg-rsl-dark rounded-lg p-4"
              >
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <h3 className="font-bold">{team.name}</h3>
                    <p className="text-sm text-gray-400">{team.purpose.replace(/-/g, ' ')}</p>
                  </div>
                  <button
                    onClick={() => handleDeleteTeam(team.id)}
                    className="text-red-400 hover:text-red-300 p-2"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>

                <div className="grid grid-cols-5 gap-2">
                  {team.slots.map(slot => (
                    <div
                      key={slot.position}
                      className="bg-rsl-darker rounded p-2 text-center text-sm"
                    >
                      {slot.champion?.name || 'Empty'}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
