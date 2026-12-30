import { useState } from 'react'
import { SearchCriteria, RankingWeights } from '../api/client'

interface SearchFormProps {
  onSubmit: (criteria: SearchCriteria, weights: RankingWeights) => void
  isLoading: boolean
}

const DEFAULT_CRITERIA: SearchCriteria = {
  deal_type: 'rent',
  city: 'Москва',
  districts: [],
  metro_stations: [],
  metro_distance_max: undefined,
  price_min: undefined,
  price_max: undefined,
  rooms_min: undefined,
  rooms_max: undefined,
  area_min: undefined,
  area_max: undefined,
  floor_min: undefined,
  floor_max: undefined,
  not_first_floor: false,
  not_last_floor: false,
  sites: ['cian', 'avito', 'yandex'],
}

const DEFAULT_WEIGHTS: RankingWeights = {
  price: 1.0,
  area: 0.8,
  metro_distance: 0.8,
  floor: 0.5,
  photos_count: 0.3,
}

export default function SearchForm({ onSubmit, isLoading }: SearchFormProps) {
  const [criteria, setCriteria] = useState<SearchCriteria>(DEFAULT_CRITERIA)
  const [weights, setWeights] = useState<RankingWeights>(DEFAULT_WEIGHTS)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(criteria, weights)
  }

  const toggleSite = (site: string) => {
    setCriteria((prev) => ({
      ...prev,
      sites: prev.sites.includes(site)
        ? prev.sites.filter((s) => s !== site)
        : [...prev.sites, site],
    }))
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Deal Type */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Deal Type
        </label>
        <div className="flex space-x-4">
          {['rent', 'sale'].map((type) => (
            <button
              key={type}
              type="button"
              onClick={() => setCriteria((prev) => ({ ...prev, deal_type: type as 'rent' | 'sale' }))}
              className={`px-4 py-2 rounded-md ${
                criteria.deal_type === type
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {type === 'rent' ? 'Rent' : 'Buy'}
            </button>
          ))}
        </div>
      </div>

      {/* Price Range */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Min Price (₽)
          </label>
          <input
            type="number"
            value={criteria.price_min || ''}
            onChange={(e) =>
              setCriteria((prev) => ({
                ...prev,
                price_min: e.target.value ? parseInt(e.target.value) : undefined,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g. 30000"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Max Price (₽)
          </label>
          <input
            type="number"
            value={criteria.price_max || ''}
            onChange={(e) =>
              setCriteria((prev) => ({
                ...prev,
                price_max: e.target.value ? parseInt(e.target.value) : undefined,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g. 80000"
          />
        </div>
      </div>

      {/* Rooms */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Min Rooms
          </label>
          <input
            type="number"
            min="0"
            max="10"
            value={criteria.rooms_min || ''}
            onChange={(e) =>
              setCriteria((prev) => ({
                ...prev,
                rooms_min: e.target.value ? parseInt(e.target.value) : undefined,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g. 1"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Max Rooms
          </label>
          <input
            type="number"
            min="0"
            max="10"
            value={criteria.rooms_max || ''}
            onChange={(e) =>
              setCriteria((prev) => ({
                ...prev,
                rooms_max: e.target.value ? parseInt(e.target.value) : undefined,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g. 3"
          />
        </div>
      </div>

      {/* Area */}
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Min Area (m²)
          </label>
          <input
            type="number"
            value={criteria.area_min || ''}
            onChange={(e) =>
              setCriteria((prev) => ({
                ...prev,
                area_min: e.target.value ? parseFloat(e.target.value) : undefined,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g. 30"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Max Area (m²)
          </label>
          <input
            type="number"
            value={criteria.area_max || ''}
            onChange={(e) =>
              setCriteria((prev) => ({
                ...prev,
                area_max: e.target.value ? parseFloat(e.target.value) : undefined,
              }))
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g. 80"
          />
        </div>
      </div>

      {/* Metro Distance */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Max Metro Distance (min walk)
        </label>
        <input
          type="number"
          value={criteria.metro_distance_max || ''}
          onChange={(e) =>
            setCriteria((prev) => ({
              ...prev,
              metro_distance_max: e.target.value ? parseInt(e.target.value) : undefined,
            }))
          }
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
          placeholder="e.g. 15"
        />
      </div>

      {/* Floor Preferences */}
      <div className="flex space-x-4">
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={criteria.not_first_floor}
            onChange={(e) =>
              setCriteria((prev) => ({ ...prev, not_first_floor: e.target.checked }))
            }
            className="h-4 w-4 text-blue-600 rounded"
          />
          <span className="ml-2 text-sm text-gray-700">Not first floor</span>
        </label>
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={criteria.not_last_floor}
            onChange={(e) =>
              setCriteria((prev) => ({ ...prev, not_last_floor: e.target.checked }))
            }
            className="h-4 w-4 text-blue-600 rounded"
          />
          <span className="ml-2 text-sm text-gray-700">Not last floor</span>
        </label>
      </div>

      {/* Sites */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Search on sites
        </label>
        <div className="flex space-x-4">
          {[
            { id: 'cian', name: 'Cian' },
            { id: 'avito', name: 'Avito' },
            { id: 'yandex', name: 'Yandex.Realty' },
          ].map((site) => (
            <label key={site.id} className="flex items-center">
              <input
                type="checkbox"
                checked={criteria.sites.includes(site.id)}
                onChange={() => toggleSite(site.id)}
                className="h-4 w-4 text-blue-600 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">{site.name}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Ranking Weights */}
      <div className="border-t pt-6">
        <h3 className="text-lg font-medium text-gray-900 mb-4">Ranking Preferences</h3>
        <div className="space-y-4">
          {[
            { key: 'price', label: 'Price importance' },
            { key: 'area', label: 'Area importance' },
            { key: 'metro_distance', label: 'Metro proximity importance' },
            { key: 'floor', label: 'Floor importance' },
            { key: 'photos_count', label: 'Photos count importance' },
          ].map(({ key, label }) => (
            <div key={key}>
              <label className="flex justify-between text-sm text-gray-700 mb-1">
                <span>{label}</span>
                <span>{weights[key as keyof RankingWeights].toFixed(1)}</span>
              </label>
              <input
                type="range"
                min="0"
                max="2"
                step="0.1"
                value={weights[key as keyof RankingWeights]}
                onChange={(e) =>
                  setWeights((prev) => ({
                    ...prev,
                    [key]: parseFloat(e.target.value),
                  }))
                }
                className="w-full"
              />
            </div>
          ))}
        </div>
      </div>

      {/* Submit */}
      <button
        type="submit"
        disabled={isLoading || criteria.sites.length === 0}
        className="w-full bg-blue-600 text-white py-3 px-4 rounded-md font-medium hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
      >
        {isLoading ? 'Searching...' : 'Search Flats'}
      </button>
    </form>
  )
}
