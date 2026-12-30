import { ExternalLink, MapPin, Home, Layers } from 'lucide-react'
import { Flat } from '../api/client'

interface ResultsTableProps {
  flats: Flat[]
  isLoading: boolean
}

export default function ResultsTable({ flats, isLoading }: ResultsTableProps) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (flats.length === 0) {
    return (
      <div className="text-center py-12 text-gray-500">
        No results found. Try adjusting your search criteria.
      </div>
    )
  }

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('ru-RU', {
      style: 'currency',
      currency: 'RUB',
      maximumFractionDigits: 0,
    }).format(price)
  }

  const getSourceColor = (source: string) => {
    switch (source) {
      case 'cian':
        return 'bg-blue-100 text-blue-800'
      case 'avito':
        return 'bg-green-100 text-green-800'
      case 'yandex':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              #
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Score
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Source
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Price
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Rooms
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Area
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Floor
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Metro
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Address
            </th>
            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Link
            </th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {flats.map((flat, index) => (
            <tr key={flat.id} className="hover:bg-gray-50">
              <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500">
                {index + 1}
              </td>
              <td className="px-4 py-4 whitespace-nowrap">
                <div className="flex items-center">
                  <div
                    className={`w-16 h-2 rounded-full ${
                      (flat.score || 0) >= 70
                        ? 'bg-green-500'
                        : (flat.score || 0) >= 40
                        ? 'bg-yellow-500'
                        : 'bg-red-500'
                    }`}
                    style={{ width: `${flat.score || 0}%`, maxWidth: '64px' }}
                  />
                  <span className="ml-2 text-sm text-gray-600">
                    {flat.score?.toFixed(1) || '-'}
                  </span>
                </div>
              </td>
              <td className="px-4 py-4 whitespace-nowrap">
                <span
                  className={`px-2 py-1 text-xs font-medium rounded-full ${getSourceColor(
                    flat.source
                  )}`}
                >
                  {flat.source}
                </span>
              </td>
              <td className="px-4 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                {formatPrice(flat.price)}
              </td>
              <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500">
                <div className="flex items-center">
                  <Home className="h-4 w-4 mr-1" />
                  {flat.rooms !== undefined ? flat.rooms : '-'}
                </div>
              </td>
              <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500">
                {flat.area ? `${flat.area} m²` : '-'}
              </td>
              <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500">
                <div className="flex items-center">
                  <Layers className="h-4 w-4 mr-1" />
                  {flat.floor && flat.total_floors
                    ? `${flat.floor}/${flat.total_floors}`
                    : flat.floor || '-'}
                </div>
              </td>
              <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500">
                {flat.metro_station ? (
                  <div className="flex items-center">
                    <MapPin className="h-4 w-4 mr-1 text-red-500" />
                    <span>{flat.metro_station}</span>
                    {flat.metro_distance_min && (
                      <span className="ml-1 text-gray-400">
                        ({flat.metro_distance_min} min)
                      </span>
                    )}
                  </div>
                ) : (
                  '-'
                )}
              </td>
              <td className="px-4 py-4 text-sm text-gray-500 max-w-xs truncate">
                {flat.address}
              </td>
              <td className="px-4 py-4 whitespace-nowrap text-sm">
                <a
                  href={flat.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800"
                >
                  <ExternalLink className="h-4 w-4" />
                </a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
