import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as api from '../lib/api'
import type { Team } from '../types'

// Get all saved teams
export function useTeams(purpose?: string) {
  return useQuery({
    queryKey: ['teams', purpose],
    queryFn: () => api.getTeams(purpose),
  })
}

export function useCreateTeam() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (team: Team) => api.createTeam(team),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['teams'] })
    },
  })
}

export function useDeleteTeam() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: api.deleteTeam,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['teams'] })
    },
  })
}

// AI suggestion options
export function useSuggestOptions() {
  return useQuery({
    queryKey: ['suggest-options'],
    queryFn: api.getSuggestOptions,
    staleTime: 1000 * 60 * 60, // 1 hour - this data rarely changes
  })
}

// Single team suggestion
export function useSuggestTeam() {
  return useMutation({
    mutationFn: api.suggestTeam,
  })
}

// Multiple best team suggestions
export function useSuggestBestTeams() {
  return useMutation({
    mutationFn: api.suggestBestTeams,
  })
}

// Bulk suggestions for multiple content types
export function useBulkSuggest() {
  return useMutation({
    mutationFn: api.bulkSuggestTeams,
  })
}

// Faction Wars teams
export function useFactionWarsTeams() {
  return useQuery({
    queryKey: ['faction-wars'],
    queryFn: api.getFactionWarsTeams,
    staleTime: 1000 * 60 * 5, // 5 minutes
  })
}
