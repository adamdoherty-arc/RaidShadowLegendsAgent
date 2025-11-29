import type { Champion } from '../types'

interface ChampionCardProps {
  champion: Champion
  onClick?: () => void
  selected?: boolean
}

function calculatePower(champion: Champion): number {
  const stats = champion.total_stats
  return Math.round(
    stats.hp * 0.1 +
    stats.attack * 1.0 +
    stats.defense * 1.0 +
    stats.speed * 5.0 +
    stats.critical_rate * 10 +
    stats.critical_damage * 5 +
    stats.resistance * 2 +
    stats.accuracy * 2
  )
}

export default function ChampionCard({ champion, onClick, selected }: ChampionCardProps) {
  const affinityColors: Record<string, string> = {
    magic: 'border-blue-500 bg-blue-500/10',
    spirit: 'border-green-500 bg-green-500/10',
    force: 'border-red-500 bg-red-500/10',
    void: 'border-purple-500 bg-purple-500/10',
  }

  const rarityColors: Record<string, string> = {
    common: 'text-gray-400',
    uncommon: 'text-green-400',
    rare: 'text-blue-400',
    epic: 'text-purple-400',
    legendary: 'text-yellow-400',
  }

  const power = champion.power ?? calculatePower(champion)

  return (
    <div
      onClick={onClick}
      className={`
        border-2 rounded-lg p-4 cursor-pointer transition-all
        ${affinityColors[champion.affinity] || 'border-gray-600'}
        ${selected ? 'ring-2 ring-yellow-400 scale-105' : 'hover:scale-102'}
      `}
    >
      <div className="flex justify-between items-start mb-2">
        <h3 className={`font-bold ${rarityColors[champion.rarity]}`}>
          {champion.name}
        </h3>
        <span className="text-xs text-gray-400">
          {'⭐'.repeat(champion.rank)}
        </span>
      </div>

      <div className="text-sm text-gray-400 mb-2">
        {champion.faction.replace(/-/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
      </div>

      <div className="grid grid-cols-2 gap-1 text-xs">
        <div>LVL {champion.level}</div>
        <div className="text-right">PWR {power.toLocaleString()}</div>
      </div>

      <div className="mt-2 grid grid-cols-4 gap-1 text-xs text-gray-500">
        <div title="HP">HP {champion.total_stats.hp}</div>
        <div title="Attack">ATK {champion.total_stats.attack}</div>
        <div title="Defense">DEF {champion.total_stats.defense}</div>
        <div title="Speed">SPD {champion.total_stats.speed}</div>
      </div>

      {champion.roles.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {champion.roles.map(role => (
            <span
              key={role}
              className="px-1.5 py-0.5 bg-purple-900/50 rounded text-xs text-purple-300"
            >
              {role}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
