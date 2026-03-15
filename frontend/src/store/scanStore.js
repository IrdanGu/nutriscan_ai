import { create } from 'zustand'

const useScanStore = create((set) => ({
  result: null,
  previewUrl: null,
  history: [],
  setResult: (result) => set({ result }),
  setPreviewUrl: (url) => set({ previewUrl: url }),
  setHistory: (history) => set({ history }),
  clearResult: () => set({ result: null, previewUrl: null }),
}))

export default useScanStore
