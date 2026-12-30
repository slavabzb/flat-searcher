import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '../test/test-utils'
import userEvent from '@testing-library/user-event'
import SearchForm from './SearchForm'

describe('SearchForm', () => {
  const mockOnSubmit = vi.fn()

  beforeEach(() => {
    mockOnSubmit.mockClear()
  })

  it('renders deal type buttons', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByText('Rent')).toBeInTheDocument()
    expect(screen.getByText('Buy')).toBeInTheDocument()
  })

  it('renders price inputs', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByPlaceholderText('e.g. 30000')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('e.g. 80000')).toBeInTheDocument()
  })

  it('renders rooms inputs', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByPlaceholderText('e.g. 1')).toBeInTheDocument()
    expect(screen.getByPlaceholderText('e.g. 3')).toBeInTheDocument()
  })

  it('renders site checkboxes', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByLabelText('Cian')).toBeInTheDocument()
    expect(screen.getByLabelText('Avito')).toBeInTheDocument()
    expect(screen.getByLabelText('Yandex.Realty')).toBeInTheDocument()
  })

  it('renders floor preference checkboxes', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByLabelText('Not first floor')).toBeInTheDocument()
    expect(screen.getByLabelText('Not last floor')).toBeInTheDocument()
  })

  it('renders ranking weight sliders', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByText('Price importance')).toBeInTheDocument()
    expect(screen.getByText('Area importance')).toBeInTheDocument()
    expect(screen.getByText('Metro proximity importance')).toBeInTheDocument()
  })

  it('renders submit button', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)
    expect(screen.getByText('Search Flats')).toBeInTheDocument()
  })

  it('shows loading state', () => {
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={true} />)
    expect(screen.getByText('Searching...')).toBeInTheDocument()
  })

  it('disables submit when no sites selected', async () => {
    const user = userEvent.setup()
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)

    // Uncheck all sites
    await user.click(screen.getByLabelText('Cian'))
    await user.click(screen.getByLabelText('Avito'))
    await user.click(screen.getByLabelText('Yandex.Realty'))

    const submitButton = screen.getByText('Search Flats')
    expect(submitButton).toBeDisabled()
  })

  it('switches deal type when clicked', async () => {
    const user = userEvent.setup()
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)

    const buyButton = screen.getByText('Buy')
    await user.click(buyButton)

    // Buy button should now be active (blue background)
    expect(buyButton).toHaveClass('bg-blue-600')
  })

  it('calls onSubmit when form is submitted', async () => {
    const user = userEvent.setup()
    render(<SearchForm onSubmit={mockOnSubmit} isLoading={false} />)

    await user.click(screen.getByText('Search Flats'))

    expect(mockOnSubmit).toHaveBeenCalledTimes(1)
    expect(mockOnSubmit).toHaveBeenCalledWith(
      expect.objectContaining({
        deal_type: 'rent',
        city: 'Москва',
        sites: expect.arrayContaining(['cian', 'avito', 'yandex']),
      }),
      expect.objectContaining({
        price: expect.any(Number),
        area: expect.any(Number),
      })
    )
  })
})
