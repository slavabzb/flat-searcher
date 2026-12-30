import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { FileSpreadsheet, ExternalLink } from 'lucide-react'
import { sheetsApi } from '../api/client'

interface SheetsExportProps {
  searchId: number
}

export default function SheetsExport({ searchId }: SheetsExportProps) {
  const [spreadsheetName, setSpreadsheetName] = useState('')

  const exportMutation = useMutation({
    mutationFn: () =>
      sheetsApi.export(searchId, spreadsheetName || undefined).then((r) => r.data),
    onSuccess: (data) => {
      window.open(data.spreadsheet_url, '_blank')
    },
  })

  return (
    <div className="bg-gray-50 rounded-lg p-4">
      <div className="flex items-center space-x-3 mb-3">
        <FileSpreadsheet className="h-5 w-5 text-green-600" />
        <span className="font-medium">Export to Google Sheets</span>
      </div>

      <div className="flex space-x-3">
        <input
          type="text"
          value={spreadsheetName}
          onChange={(e) => setSpreadsheetName(e.target.value)}
          placeholder="Spreadsheet name (optional)"
          className="flex-1 px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-green-500 focus:border-green-500"
        />
        <button
          onClick={() => exportMutation.mutate()}
          disabled={exportMutation.isPending}
          className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-md text-sm hover:bg-green-700 disabled:bg-gray-400"
        >
          {exportMutation.isPending ? (
            'Exporting...'
          ) : (
            <>
              <ExternalLink className="h-4 w-4" />
              <span>Export</span>
            </>
          )}
        </button>
      </div>

      {exportMutation.isError && (
        <p className="mt-2 text-sm text-red-600">
          Export failed. Make sure credentials.json is configured on the server.
        </p>
      )}
    </div>
  )
}
