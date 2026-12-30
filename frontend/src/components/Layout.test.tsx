import { describe, it, expect } from 'vitest'
import { render, screen } from '../test/test-utils'
import Layout from './Layout'

describe('Layout', () => {
  it('renders the header with app name', () => {
    render(<Layout>Content</Layout>)
    expect(screen.getByText('Flat Searcher')).toBeInTheDocument()
  })

  it('renders navigation links', () => {
    render(<Layout>Content</Layout>)
    expect(screen.getByText('Search')).toBeInTheDocument()
    expect(screen.getByText('Settings')).toBeInTheDocument()
  })

  it('renders children content', () => {
    render(<Layout><div>Test Content</div></Layout>)
    expect(screen.getByText('Test Content')).toBeInTheDocument()
  })

  it('renders footer', () => {
    render(<Layout>Content</Layout>)
    expect(screen.getByText(/Find your perfect apartment/)).toBeInTheDocument()
  })
})
