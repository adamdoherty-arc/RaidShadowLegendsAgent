export interface ChampionStats {
  hp: number
  attack: number
  defense: number
  speed: number
  critical_rate: number
  critical_damage: number
  resistance: number
  accuracy: number
}

export interface Skill {
  name: string
  description: string
  skill_type: string
  cooldown: number
  targets?: string
  applies_debuffs?: string[]
  applies_buffs?: string[]
  debuff_chance?: number
  buff_duration?: number
  turn_meter_fill?: number
  turn_meter_deplete?: number
  hits?: number
}

export interface AuraInfo {
  stat: string
  value: number
  area: string
}

export interface Champion {
  id: string
  name: string
  affinity: 'magic' | 'spirit' | 'force' | 'void'
  rarity: 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary'
  faction: string
  level: number
  rank: number
  ascension: number
  base_stats: ChampionStats
  total_stats: ChampionStats
  in_vault: boolean
  locked: boolean
  skills: Skill[]
  skill_levels: number[]
  aura?: AuraInfo
  roles: string[]
  synergizes_with: string[]
  ratings: Record<string, number>
  power: number
  effective_hp: number
}

export interface TeamSlot {
  position: number
  champion: Champion | null
  role_requirement?: string
}

export interface Team {
  id: string
  name: string
  description: string
  slots: TeamSlot[]
  purpose: string
  win_rate?: number
  avg_time_seconds?: number
}

export interface ContentType {
  value: string
  label: string
  team_size: number
  min_speed: number
  min_accuracy: number
}

export interface Role {
  value: string
  label: string
}

export interface SuggestOptions {
  content_types: ContentType[]
  roles: Role[]
}

export interface RosterStats {
  total_champions: number
  by_rarity: Record<string, number>
  by_faction: Record<string, number>
  by_affinity: Record<string, number>
  avg_power: number
  max_power: number
}

// Utility type for affinity colors
export const AFFINITY_COLORS: Record<string, string> = {
  magic: 'text-blue-400',
  spirit: 'text-green-400',
  force: 'text-red-400',
  void: 'text-purple-400',
}

export const RARITY_COLORS: Record<string, string> = {
  common: 'text-gray-400',
  uncommon: 'text-green-400',
  rare: 'text-blue-400',
  epic: 'text-purple-400',
  legendary: 'text-yellow-400',
}

export const AFFINITY_BG_COLORS: Record<string, string> = {
  magic: 'border-blue-500 bg-blue-500/10',
  spirit: 'border-green-500 bg-green-500/10',
  force: 'border-red-500 bg-red-500/10',
  void: 'border-purple-500 bg-purple-500/10',
}
