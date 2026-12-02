import { describe, it, expect, vi } from 'vitest'
import { fetchSidebarData } from './sidebar'

// Mock axios_instance
vi.mock('@/api/axios_instance', () => ({
  default: {
    get: vi.fn(),
  },
}))

import axios_instance from '@/api/axios_instance'

describe('fetchSidebarData', () => {
  it('returns categories and tags from API', async () => {
    const mockCategories = [{ id: 1, name: 'Tech', slug: 'tech' }]
    const mockTags = [{ id: 1, name: 'Python', slug: 'python' }]

    axios_instance.get.mockImplementation((url) => {
      if (url.includes('categories')) {
        return Promise.resolve({ data: mockCategories })
      }
      return Promise.resolve({ data: mockTags })
    })

    const result = await fetchSidebarData()
    expect(result.categories).toEqual(mockCategories)
    expect(result.tags).toEqual(mockTags)
    expect(axios_instance.get).toHaveBeenCalledTimes(2)
  })
})
