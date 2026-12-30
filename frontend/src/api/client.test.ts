import { describe, it, expect } from 'vitest'
import { api } from './client'

describe('API Client', () => {
  it('has correct base URL', () => {
    expect(api.defaults.baseURL).toContain('/api')
  })

  it('has correct content type header', () => {
    expect(api.defaults.headers['Content-Type']).toBe('application/json')
  })
})
