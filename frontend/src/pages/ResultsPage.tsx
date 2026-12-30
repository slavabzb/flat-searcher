import { useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, RefreshCw, AlertCircle, CheckCircle } from 'lucide-react'
import ResultsTable from '../components/ResultsTable'
import SheetsExport from '../components/SheetsExport'
import { searchApi } from '../api/client'

export default function ResultsPage() {
  const { searchId } = useParams<{ searchId: string }>()
  const id = parseInt(searchId || '0')

  const {
    data: search,
    isLoading: searchLoading,
    refetch: refetchSearch,
  } = useQuery({
    queryKey: ['search', id],
    queryFn: () => searchApi.get(id).then((r) => r.data),
    refetchInterval: (query) => {
      // Poll while search is running
      const status = query.state.data?.status
      return status === 'pending' || status === 'running' ? 2000 : false
    },
  })

  const { data: results, isLoading: resultsLoading } = useQuery({
    queryKey: ['search-results', id],
    queryFn: () => searchApi.getResults(id).then((r) => r.data),
    enabled: search?.status === 'completed',
  })

  const getStatusBadge = () => {
    switch (search?.status) {
      case 'pending':
        return (
          <span className="flex items-center text-yellow-600">
            <RefreshCw className="h-4 w-4 mr-1 animate-spin" />
            Pending
          </span>
        )
      case 'running':
        return (
          <span className="flex items-center text-blue-600">
            <RefreshCw className="h-4 w-4 mr-1 animate-spin" />
            Searching...
          </span>
        )
      case 'completed':
        return (
          <span className="flex items-center text-green-600">
            <CheckCircle className="h-4 w-4 mr-1" />
            Completed
          </span>
        )
      case 'failed':
        return (
          <span className="flex items-center text-red-600">
            <AlertCircle className="h-4 w-4 mr-1" />
            Failed
          </span>
        )
      default:
        return null
    }
  }

  if (searchLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (!search) {
    return (
      <div className="text-center py-12">
        <AlertCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900">Search not found</h2>
        <Link to="/" className="mt-4 text-blue-600 hover:text-blue-800">
          Start a new search
        </Link>
      </div>
    )
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <Link
          to="/"
          className="flex items-center text-sm text-gray-600 hover:text-gray-900 mb-4"
        >
          <ArrowLeft className="h-4 w-4 mr-1" />
          Back to search
        </Link>

        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Search Results</h1>
            <div className="mt-1 flex items-center space-x-4 text-sm text-gray-500">
              <span>
                {new Date(search.created_at).toLocaleString()}
              </span>
              {getStatusBadge()}
              {search.status === 'completed' && (
                <span>{search.results_count} flats found</span>
              )}
            </div>
          </div>

          {search.status === 'completed' && (
            <SheetsExport searchId={id} />
          )}
        </div>
      </div>

      {/* Error message */}
      {search.status === 'failed' && search.error_message && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
          <h3 className="font-medium text-red-800">Search failed</h3>
          <p className="mt-1 text-sm text-red-700">{search.error_message}</p>
        </div>
      )}

      {/* Loading state */}
      {(search.status === 'pending' || search.status === 'running') && (
        <div className="bg-white rounded-lg shadow-sm border p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <h3 className="text-lg font-medium text-gray-900">
            Searching for flats...
          </h3>
          <p className="mt-2 text-gray-600">
            This may take a few minutes. We're scanning multiple sites for you.
          </p>
        </div>
      )}

      {/* Results table */}
      {search.status === 'completed' && (
        <div className="bg-white rounded-lg shadow-sm border">
          <ResultsTable flats={results || []} isLoading={resultsLoading} />
        </div>
      )}
    </div>
  )
}
