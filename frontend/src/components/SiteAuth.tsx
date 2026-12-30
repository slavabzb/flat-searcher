import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Check, X, AlertCircle } from 'lucide-react'
import { SiteConfig, sitesApi } from '../api/client'

interface SiteAuthProps {
  site: SiteConfig
}

export default function SiteAuth({ site }: SiteAuthProps) {
  const [cookiesInput, setCookiesInput] = useState('')
  const [isEditing, setIsEditing] = useState(false)
  const queryClient = useQueryClient()

  const updateCookies = useMutation({
    mutationFn: (cookies: object[]) => sitesApi.updateCookies(site.site, cookies),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sites'] })
      setIsEditing(false)
      setCookiesInput('')
    },
  })

  const deleteCookies = useMutation({
    mutationFn: () => sitesApi.deleteCookies(site.site),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sites'] })
    },
  })

  const handleSubmit = () => {
    try {
      const cookies = JSON.parse(cookiesInput)
      if (Array.isArray(cookies)) {
        updateCookies.mutate(cookies)
      } else {
        alert('Cookies must be a JSON array')
      }
    } catch {
      alert('Invalid JSON format')
    }
  }

  const getSiteName = (siteId: string) => {
    switch (siteId) {
      case 'cian':
        return 'Cian.ru'
      case 'avito':
        return 'Avito.ru'
      case 'yandex':
        return 'Yandex.Realty'
      default:
        return siteId
    }
  }

  return (
    <div className="border rounded-lg p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-3">
          <h3 className="font-medium text-gray-900">{getSiteName(site.site)}</h3>
          {site.has_cookies ? (
            <span className="flex items-center text-sm text-green-600">
              <Check className="h-4 w-4 mr-1" />
              Configured
            </span>
          ) : (
            <span className="flex items-center text-sm text-yellow-600">
              <AlertCircle className="h-4 w-4 mr-1" />
              Not configured
            </span>
          )}
        </div>

        {site.has_cookies && !isEditing && (
          <button
            onClick={() => deleteCookies.mutate()}
            className="text-sm text-red-600 hover:text-red-800"
          >
            Remove cookies
          </button>
        )}
      </div>

      {isEditing ? (
        <div className="space-y-3">
          <p className="text-sm text-gray-600">
            Paste cookies as JSON array. You can export cookies using browser extensions
            like "EditThisCookie" or "Cookie-Editor".
          </p>
          <textarea
            value={cookiesInput}
            onChange={(e) => setCookiesInput(e.target.value)}
            placeholder='[{"name": "...", "value": "...", "domain": "..."}, ...]'
            className="w-full h-32 px-3 py-2 border border-gray-300 rounded-md text-sm font-mono focus:ring-blue-500 focus:border-blue-500"
          />
          <div className="flex space-x-2">
            <button
              onClick={handleSubmit}
              disabled={updateCookies.isPending}
              className="px-4 py-2 bg-blue-600 text-white rounded-md text-sm hover:bg-blue-700 disabled:bg-gray-400"
            >
              {updateCookies.isPending ? 'Saving...' : 'Save Cookies'}
            </button>
            <button
              onClick={() => {
                setIsEditing(false)
                setCookiesInput('')
              }}
              className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md text-sm hover:bg-gray-200"
            >
              Cancel
            </button>
          </div>
        </div>
      ) : (
        <div>
          <p className="text-sm text-gray-600 mb-3">
            {site.has_cookies
              ? `Last updated: ${
                  site.updated_at
                    ? new Date(site.updated_at).toLocaleDateString()
                    : 'Unknown'
                }`
              : 'Add cookies to enable searching on this site.'}
          </p>
          <button
            onClick={() => setIsEditing(true)}
            className="text-sm text-blue-600 hover:text-blue-800"
          >
            {site.has_cookies ? 'Update cookies' : 'Add cookies'}
          </button>
        </div>
      )}
    </div>
  )
}
