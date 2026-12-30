import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import SearchForm from '../components/SearchForm'
import { searchApi, SearchCriteria, RankingWeights } from '../api/client'

export default function SearchPage() {
  const navigate = useNavigate()
  const [error, setError] = useState<string | null>(null)

  const createSearch = useMutation({
    mutationFn: (data: { criteria: SearchCriteria; ranking_weights: RankingWeights }) =>
      searchApi.create(data).then((r) => r.data),
    onSuccess: (data) => {
      navigate(`/results/${data.id}`)
    },
    onError: (err: Error) => {
      setError(err.message || 'Failed to start search')
    },
  })

  const handleSubmit = (criteria: SearchCriteria, weights: RankingWeights) => {
    setError(null)
    createSearch.mutate({ criteria, ranking_weights: weights })
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Find Your Perfect Flat</h1>
        <p className="mt-2 text-gray-600">
          Search across Cian, Avito, and Yandex.Realty at once. Configure your preferences
          and let us rank the results for you.
        </p>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      <div className="bg-white rounded-lg shadow-sm border p-6">
        <SearchForm onSubmit={handleSubmit} isLoading={createSearch.isPending} />
      </div>
    </div>
  )
}
