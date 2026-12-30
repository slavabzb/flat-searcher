import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/test-utils'
import ResultsTable from './ResultsTable'
import { Flat } from '../api/client'

const mockFlats: Flat[] = [
  {
    id: 1,
    source: 'cian',
    external_id: '123',
    url: 'https://cian.ru/flat/123/',
    price: 50000,
    rooms: 2,
    area: 55,
    floor: 5,
    total_floors: 9,
    address: 'ул. Тестовая, д. 1',
    metro_station: 'Арбатская',
    metro_distance_min: 5,
    photos: [],
    scraped_at: '2024-01-01T00:00:00Z',
    score: 85.5,
  },
  {
    id: 2,
    source: 'avito',
    external_id: '456',
    url: 'https://avito.ru/item/456',
    price: 35000,
    rooms: 1,
    area: 32,
    floor: 3,
    total_floors: 5,
    address: 'ул. Примерная, д. 10',
    metro_station: 'Парк Культуры',
    metro_distance_min: 10,
    photos: [],
    scraped_at: '2024-01-01T00:00:00Z',
    score: 72.3,
  },
]

describe('ResultsTable', () => {
  it('renders loading spinner when loading', () => {
    render(<ResultsTable flats={[]} isLoading={true} />)
    // Check for spinner (animate-spin class)
    expect(document.querySelector('.animate-spin')).toBeInTheDocument()
  })

  it('renders empty state when no flats', () => {
    render(<ResultsTable flats={[]} isLoading={false} />)
    expect(screen.getByText(/No results found/)).toBeInTheDocument()
  })

  it('renders table headers', () => {
    render(<ResultsTable flats={mockFlats} isLoading={false} />)
    expect(screen.getByText('Score')).toBeInTheDocument()
    expect(screen.getByText('Source')).toBeInTheDocument()
    expect(screen.getByText('Price')).toBeInTheDocument()
    expect(screen.getByText('Rooms')).toBeInTheDocument()
    expect(screen.getByText('Area')).toBeInTheDocument()
    expect(screen.getByText('Floor')).toBeInTheDocument()
    expect(screen.getByText('Metro')).toBeInTheDocument()
    expect(screen.getByText('Address')).toBeInTheDocument()
  })

  it('renders flat data', () => {
    render(<ResultsTable flats={mockFlats} isLoading={false} />)

    // Check sources are rendered
    expect(screen.getByText('cian')).toBeInTheDocument()
    expect(screen.getByText('avito')).toBeInTheDocument()

    // Check addresses are rendered
    expect(screen.getByText('ул. Тестовая, д. 1')).toBeInTheDocument()
    expect(screen.getByText('ул. Примерная, д. 10')).toBeInTheDocument()

    // Check metro stations
    expect(screen.getByText('Арбатская')).toBeInTheDocument()
    expect(screen.getByText('Парк Культуры')).toBeInTheDocument()
  })

  it('renders scores', () => {
    render(<ResultsTable flats={mockFlats} isLoading={false} />)
    expect(screen.getByText('85.5')).toBeInTheDocument()
    expect(screen.getByText('72.3')).toBeInTheDocument()
  })

  it('renders floor info', () => {
    render(<ResultsTable flats={mockFlats} isLoading={false} />)
    expect(screen.getByText('5/9')).toBeInTheDocument()
    expect(screen.getByText('3/5')).toBeInTheDocument()
  })

  it('renders external links', () => {
    render(<ResultsTable flats={mockFlats} isLoading={false} />)
    const links = screen.getAllByRole('link')
    expect(links.length).toBeGreaterThanOrEqual(2)
    expect(links[0]).toHaveAttribute('href', 'https://cian.ru/flat/123/')
    expect(links[0]).toHaveAttribute('target', '_blank')
  })

  it('renders rank numbers', () => {
    render(<ResultsTable flats={mockFlats} isLoading={false} />)
    // Multiple elements with "1" and "2" (rank and rooms), use getAllBy
    const ones = screen.getAllByText('1')
    const twos = screen.getAllByText('2')
    expect(ones.length).toBeGreaterThan(0)
    expect(twos.length).toBeGreaterThan(0)
  })
})
