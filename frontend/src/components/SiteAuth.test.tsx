import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '../test/test-utils'
import userEvent from '@testing-library/user-event'
import SiteAuth from './SiteAuth'
import { SiteConfig } from '../api/client'

describe('SiteAuth', () => {
  const siteWithoutCookies: SiteConfig = {
    site: 'cian',
    enabled: true,
    has_cookies: false,
  }

  const siteWithCookies: SiteConfig = {
    site: 'avito',
    enabled: true,
    has_cookies: true,
    updated_at: '2024-01-15T10:30:00Z',
  }

  it('renders site name correctly', () => {
    render(<SiteAuth site={siteWithoutCookies} />)
    expect(screen.getByText('Cian.ru')).toBeInTheDocument()
  })

  it('shows "Not configured" when no cookies', () => {
    render(<SiteAuth site={siteWithoutCookies} />)
    expect(screen.getByText('Not configured')).toBeInTheDocument()
  })

  it('shows "Configured" when has cookies', () => {
    render(<SiteAuth site={siteWithCookies} />)
    expect(screen.getByText('Configured')).toBeInTheDocument()
  })

  it('shows "Add cookies" button when no cookies', () => {
    render(<SiteAuth site={siteWithoutCookies} />)
    expect(screen.getByText('Add cookies')).toBeInTheDocument()
  })

  it('shows "Update cookies" button when has cookies', () => {
    render(<SiteAuth site={siteWithCookies} />)
    expect(screen.getByText('Update cookies')).toBeInTheDocument()
  })

  it('shows "Remove cookies" button when has cookies', () => {
    render(<SiteAuth site={siteWithCookies} />)
    expect(screen.getByText('Remove cookies')).toBeInTheDocument()
  })

  it('opens edit mode when clicking "Add cookies"', async () => {
    const user = userEvent.setup()
    render(<SiteAuth site={siteWithoutCookies} />)

    await user.click(screen.getByText('Add cookies'))

    // The placeholder contains JSON example with "name", "value", etc.
    expect(screen.getByRole('textbox')).toBeInTheDocument()
    expect(screen.getByText('Save Cookies')).toBeInTheDocument()
    expect(screen.getByText('Cancel')).toBeInTheDocument()
  })

  it('closes edit mode when clicking Cancel', async () => {
    const user = userEvent.setup()
    render(<SiteAuth site={siteWithoutCookies} />)

    await user.click(screen.getByText('Add cookies'))
    await user.click(screen.getByText('Cancel'))

    expect(screen.queryByPlaceholderText(/cookies/i)).not.toBeInTheDocument()
    expect(screen.getByText('Add cookies')).toBeInTheDocument()
  })

  it('renders avito site name correctly', () => {
    render(<SiteAuth site={siteWithCookies} />)
    expect(screen.getByText('Avito.ru')).toBeInTheDocument()
  })

  it('renders yandex site name correctly', () => {
    const yandexSite: SiteConfig = {
      site: 'yandex',
      enabled: true,
      has_cookies: false,
    }
    render(<SiteAuth site={yandexSite} />)
    expect(screen.getByText('Yandex.Realty')).toBeInTheDocument()
  })
})
