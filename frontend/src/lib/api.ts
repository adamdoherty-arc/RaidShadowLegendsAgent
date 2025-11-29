import axios, { AxiosError } from 'axios'
import type { Champion, Team, SuggestOptions, RosterStats } from '../types'

// Create axios instance with defaults
const api = axios.create({
  baseURL: '/api',
  timeout: 30000, // 30 second timeout
  headers: {
    'Content-Type': 'application/json',
  },
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    const message = (error.response?.data as any)?.detail || error.message
    console.error('API Error:', message)
    return Promise.reject(new Error(message))
  }
)

// Types for API responses
interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

interface ChampionSearchParams {
  q?: string
  faction?: string
  affinity?: string
  rarity?: string
  page?: number
  page_size?: number
}

// Health check
export async function healthCheck(): Promise<{ status: string; version: string }> {
  const { data } = await api.get('/health')
  return data
}

// Champions
export async function getChampions(
  params?: ChampionSearchParams
): Promise<PaginatedResponse<Champion>> {
  const { data } = await api.get('/champions', { params })
  return data
}

export async function getAllChampions(): Promise<{ champions: Champion[]; count: number }> {
  const { data } = await api.get('/champions/all')
  return data
}

export async function getChampion(championId: string): Promise<Champion> {
  const { data } = await api.get(`/champions/${championId}`)
  return data
}

export async function loadDemoData(): Promise<{ message: string; count: number }> {
  const { data } = await api.post('/champions/demo')
  return data
}

export async function syncChampions(): Promise<{ message: string; count: number }> {
  const { data } = await api.post('/champions/sync')
  return data
}

export async function importChampions(
  champions: Record<string, unknown>[]
): Promise<{ message: string; count: number; errors?: { index: number; error: string; name: string }[] }> {
  const { data } = await api.post('/champions/import', { champions })
  return data
}

export async function updateChampionRoles(
  championId: string,
  roles: string[]
): Promise<Champion> {
  const { data } = await api.patch(`/champions/${championId}/roles`, { roles })
  return data
}

// Teams
export async function getTeams(purpose?: string): Promise<{ teams: Team[]; count: number }> {
  const { data } = await api.get('/teams', { params: purpose ? { purpose } : undefined })
  return data
}

export async function createTeam(team: Team): Promise<Team> {
  const { data } = await api.post('/teams', team)
  return data
}

export async function deleteTeam(teamId: string): Promise<void> {
  await api.delete(`/teams/${teamId}`)
}

// AI-powered Suggestions
export async function getSuggestOptions(): Promise<SuggestOptions> {
  const { data } = await api.get('/suggest/options')
  return data
}

export async function suggestTeam(params: {
  content_type: string
  exclude_champion_ids?: string[]
  required_champion_ids?: string[]
}): Promise<Team> {
  const { data } = await api.post('/suggest', params)
  return data
}

export async function suggestBestTeams(params: {
  content_type: string
  exclude_champion_ids?: string[]
  top_n?: number
}): Promise<{ teams: Team[]; count: number; content_type: string }> {
  const { data } = await api.post('/suggest/best', params, {
    params: { top_n: params.top_n || 5 },
  })
  return data
}

export async function bulkSuggestTeams(params: {
  content_types: string[]
  exclude_champion_ids?: string[]
}): Promise<{ suggestions: Record<string, Team | null> }> {
  const { data } = await api.post('/suggest/bulk', params)
  return data
}

export async function getFactionWarsTeams(): Promise<{ teams: Record<string, Team>; count: number }> {
  const { data } = await api.get('/faction-wars')
  return data
}

// Stats
export async function getRosterStats(): Promise<RosterStats> {
  const { data } = await api.get('/stats')
  return data
}

// Export the api instance for custom requests
export { api }
