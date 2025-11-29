import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as api from '../lib/api'

// Get all champions (for most use cases)
export function useChampions() {
  return useQuery({
    queryKey: ['champions', 'all'],
    queryFn: api.getAllChampions,
    staleTime: 1000 * 60 * 5, // 5 minutes
  })
}

// Get paginated champions with search/filter
export function useChampionSearch(params?: {
  q?: string
  faction?: string
  affinity?: string
  rarity?: string
  page?: number
  page_size?: number
}) {
  return useQuery({
    queryKey: ['champions', 'search', params],
    queryFn: () => api.getChampions(params),
    enabled: !!params,
  })
}

// Get single champion
export function useChampion(championId: string) {
  return useQuery({
    queryKey: ['champions', championId],
    queryFn: () => api.getChampion(championId),
    enabled: !!championId,
  })
}

// Get roster stats
export function useRosterStats() {
  return useQuery({
    queryKey: ['roster', 'stats'],
    queryFn: api.getRosterStats,
    staleTime: 1000 * 60 * 5,
  })
}

// Mutations
export function useLoadDemoData() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: api.loadDemoData,
    onSuccess: () => {
      // Invalidate all champion-related queries
      queryClient.invalidateQueries({ queryKey: ['champions'] })
      queryClient.invalidateQueries({ queryKey: ['roster'] })
      queryClient.invalidateQueries({ queryKey: ['teams'] })
      queryClient.invalidateQueries({ queryKey: ['faction-wars'] })
    },
  })
}

export function useSyncChampions() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: api.syncChampions,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['champions'] })
      queryClient.invalidateQueries({ queryKey: ['roster'] })
      queryClient.invalidateQueries({ queryKey: ['teams'] })
      queryClient.invalidateQueries({ queryKey: ['faction-wars'] })
    },
  })
}

export function useImportChampions() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (champions: Record<string, unknown>[]) => api.importChampions(champions),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['champions'] })
      queryClient.invalidateQueries({ queryKey: ['roster'] })
      queryClient.invalidateQueries({ queryKey: ['teams'] })
      queryClient.invalidateQueries({ queryKey: ['faction-wars'] })
    },
  })
}

export function useUpdateChampionRoles() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ championId, roles }: { championId: string; roles: string[] }) =>
      api.updateChampionRoles(championId, roles),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['champions'] })
    },
  })
}
