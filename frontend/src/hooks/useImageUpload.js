import { useState, useCallback } from 'react'
import useScanStore from '../store/scanStore'

export default function useImageUpload() {
  const [file, setFile] = useState(null)
  const setPreviewUrl = useScanStore((s) => s.setPreviewUrl)
  const clearResult = useScanStore((s) => s.clearResult)

  const onDrop = useCallback((acceptedFiles) => {
    const f = acceptedFiles[0]
    if (!f) return
    setFile(f)
    clearResult()
    const url = URL.createObjectURL(f)
    setPreviewUrl(url)
  }, [clearResult, setPreviewUrl])

  const reset = useCallback(() => {
    setFile(null)
    clearResult()
  }, [clearResult])

  return { file, onDrop, reset }
}
