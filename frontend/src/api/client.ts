import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Types
export interface SearchCriteria {
  deal_type: 'rent' | 'sale'
  city: string
  districts: string[]
  metro_stations: string[]
  metro_distance_max?: number
  price_min?: number
  price_max?: number
  rooms_min?: number
  rooms_max?: number
  area_min?: number
  area_max?: number
  floor_min?: number
  floor_max?: number
  not_first_floor: boolean
  not_last_floor: boolean
  sites: string[]
}

export interface RankingWeights {
  price: number
  area: number
  metro_distance: number
  floor: number
  photos_count: number
}

export interface SearchCreate {
  criteria: SearchCriteria
  ranking_weights: RankingWeights
}

export interface SearchResponse {
  id: number
  created_at: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  error_message?: string
  results_count: number
}

export interface Flat {
  id: number
  source: string
  external_id: string
  url: string
  price: number
  rooms?: number
  area?: number
  floor?: number
  total_floors?: number
  address: string
  metro_station?: string
  metro_distance_min?: number
  district?: string
  description?: string
  photos: string[]
  published_at?: string
  scraped_at: string
  score?: number
}

export interface SiteConfig {
  site: string
  enabled: boolean
  has_cookies: boolean
  updated_at?: string
}

export interface AuthStatus {
  authenticated: boolean
  email?: string
}

// API functions
export const searchApi = {
  create: (data: SearchCreate) => api.post<SearchResponse>('/search/', data),
  get: (id: number) => api.get<SearchResponse>(`/search/${id}`),
  getResults: (id: number, skip = 0, limit = 50) =>
    api.get<Flat[]>(`/search/${id}/results`, { params: { skip, limit } }),
  list: (skip = 0, limit = 20) =>
    api.get<SearchResponse[]>('/search/', { params: { skip, limit } }),
}

export const sitesApi = {
  list: () => api.get<SiteConfig[]>('/sites/'),
  get: (site: string) => api.get<SiteConfig>(`/sites/${site}`),
  updateCookies: (site: string, cookies: object[]) =>
    api.put(`/sites/${site}/cookies`, { cookies }),
  deleteCookies: (site: string) => api.delete(`/sites/${site}/cookies`),
  toggleEnabled: (site: string, enabled: boolean) =>
    api.put(`/sites/${site}/enabled`, null, { params: { enabled } }),
}

export const sheetsApi = {
  export: (searchId: number, spreadsheetName?: string) =>
    api.post<{ spreadsheet_url: string }>('/sheets/export', {
      search_id: searchId,
      spreadsheet_name: spreadsheetName,
    }),
}

export const rankingApi = {
  getPresets: () =>
    api.get<{ name: string; description: string; weights: RankingWeights }[]>(
      '/ranking/presets'
    ),
}
