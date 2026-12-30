import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/test-utils'
import SheetsExport from './SheetsExport'

describe('SheetsExport', () => {
  it('renders export section', () => {
    render(<SheetsExport searchId={1} />)
    expect(screen.getByText('Export to Google Sheets')).toBeInTheDocument()
  })

  it('renders spreadsheet name input', () => {
    render(<SheetsExport searchId={1} />)
    expect(screen.getByPlaceholderText(/Spreadsheet name/)).toBeInTheDocument()
  })

  it('renders export button', () => {
    render(<SheetsExport searchId={1} />)
    expect(screen.getByText('Export')).toBeInTheDocument()
  })
})
