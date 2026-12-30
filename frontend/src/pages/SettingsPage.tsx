import { useQuery } from '@tanstack/react-query'
import SiteAuth from '../components/SiteAuth'
import { sitesApi } from '../api/client'

export default function SettingsPage() {
  const { data: sites, isLoading: sitesLoading } = useQuery({
    queryKey: ['sites'],
    queryFn: () => sitesApi.list().then((r) => r.data),
  })

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Settings</h1>

      {/* Site Cookies Section */}
      <section className="mb-8">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Site Authentication</h2>
        <p className="text-gray-600 mb-4">
          Configure cookies for each realty site to enable searching. Log in to each site
          in your browser, then export and paste the cookies here.
        </p>

        {sitesLoading ? (
          <div className="animate-pulse space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-24 bg-gray-200 rounded-lg" />
            ))}
          </div>
        ) : (
          <div className="space-y-4">
            {sites?.map((site) => (
              <SiteAuth key={site.site} site={site} />
            ))}
          </div>
        )}
      </section>

      {/* Instructions */}
      <section className="mt-8 p-4 bg-blue-50 rounded-lg">
        <h3 className="font-medium text-blue-900 mb-2">How to get cookies</h3>
        <ol className="text-sm text-blue-800 space-y-2 list-decimal list-inside">
          <li>Install a browser extension like "EditThisCookie" or "Cookie-Editor"</li>
          <li>Log in to the realty site (Cian, Avito, etc.)</li>
          <li>Click the extension icon and export all cookies as JSON</li>
          <li>Paste the JSON in the cookie input above</li>
        </ol>
      </section>

      {/* Google Sheets info */}
      <section className="mt-8 p-4 bg-green-50 rounded-lg">
        <h3 className="font-medium text-green-900 mb-2">Google Sheets Export</h3>
        <p className="text-sm text-green-800">
          Export is configured via credentials.json on the server. The first export will
          open a browser window for Google authentication. After that, the token is cached.
        </p>
      </section>
    </div>
  )
}
