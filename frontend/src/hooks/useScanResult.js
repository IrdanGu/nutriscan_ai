import { useState, useCallback } from 'react'
import { scanImage } from '../services/api'
import useScanStore from '../store/scanStore'

export default function useScanResult() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const setResult = useScanStore((s) => s.setResult)

  const scan = useCallback(async (file) => {
    if (!file) return
    setLoading(true)
    setError(null)
    try {
      const response = await scanImage(file)
      setResult(response.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [setResult])

  return { scan, loading, error }
}
