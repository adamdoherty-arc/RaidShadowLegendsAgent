import { useState } from 'react'
import { Search, Filter, SortAsc } from 'lucide-react'
import { useChampions } from '../hooks/useChampions'
import ChampionCard from './ChampionCard'
import type { Champion } from '../types'

type SortField = 'name' | 'power' | 'level' | 'rarity'

const rarityOrder = ['legendary', 'epic', 'rare', 'uncommon', 'common']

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

export default function Roster() {
  const { data, isLoading, error } = useChampions()
  const [search, setSearch] = useState('')
  const [sortBy, setSortBy] = useState<SortField>('power')
  const [filterAffinity, setFilterAffinity] = useState<string>('')
  const [filterRarity, setFilterRarity] = useState<string>('')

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
        <p className="text-red-400">Error loading champions. Is the API server running?</p>
      </div>
    )
  }

  const champions = data?.champions || []

  if (champions.length === 0) {
    return (
      <div className="text-center py-12">
        <h2 className="text-xl font-bold mb-4">No Champions Found</h2>
        <p className="text-gray-400 mb-4">
          Load demo data or sync from Raid Toolkit in Settings.
        </p>
      </div>
    )
  }

  // Filter champions
  let filtered = champions.filter(c => {
    if (search && !c.name.toLowerCase().includes(search.toLowerCase())) {
      return false
    }
    if (filterAffinity && c.affinity !== filterAffinity) {
      return false
    }
    if (filterRarity && c.rarity !== filterRarity) {
      return false
    }
    return true
  })

  // Sort champions
  filtered.sort((a, b) => {
    switch (sortBy) {
      case 'name':
        return a.name.localeCompare(b.name)
      case 'power':
        return calculatePower(b) - calculatePower(a)
      case 'level':
        return b.level - a.level
      case 'rarity':
        return rarityOrder.indexOf(a.rarity) - rarityOrder.indexOf(b.rarity)
      default:
        return 0
    }
  })

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold">Champion Roster</h2>
        <span className="text-gray-400">{champions.length} champions</span>
      </div>

      {/* Filters */}
      <div className="bg-rsl-dark rounded-lg p-4 mb-6 flex flex-wrap gap-4">
        {/* Search */}
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
          <input
            type="text"
            placeholder="Search champions..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2 bg-rsl-darker border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-purple-500"
          />
        </div>

        {/* Affinity Filter */}
        <div className="flex items-center gap-2">
          <Filter size={18} className="text-gray-400" />
          <select
            value={filterAffinity}
            onChange={e => setFilterAffinity(e.target.value)}
            className="bg-rsl-darker border border-gray-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-purple-500"
          >
            <option value="">All Affinities</option>
            <option value="magic">Magic</option>
            <option value="spirit">Spirit</option>
            <option value="force">Force</option>
            <option value="void">Void</option>
          </select>
        </div>

        {/* Rarity Filter */}
        <select
          value={filterRarity}
          onChange={e => setFilterRarity(e.target.value)}
          className="bg-rsl-darker border border-gray-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-purple-500"
        >
          <option value="">All Rarities</option>
          <option value="legendary">Legendary</option>
          <option value="epic">Epic</option>
          <option value="rare">Rare</option>
          <option value="uncommon">Uncommon</option>
          <option value="common">Common</option>
        </select>

        {/* Sort */}
        <div className="flex items-center gap-2">
          <SortAsc size={18} className="text-gray-400" />
          <select
            value={sortBy}
            onChange={e => setSortBy(e.target.value as SortField)}
            className="bg-rsl-darker border border-gray-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-purple-500"
          >
            <option value="power">Sort by Power</option>
            <option value="name">Sort by Name</option>
            <option value="level">Sort by Level</option>
            <option value="rarity">Sort by Rarity</option>
          </select>
        </div>
      </div>

      {/* Champion Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
        {filtered.map(champion => (
          <ChampionCard key={champion.id} champion={champion} />
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="text-center py-12 text-gray-400">
          No champions match your filters.
        </div>
      )}
    </div>
  )
}
