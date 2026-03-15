import ImageUploader from '../components/scan/ImageUploader'
import NutritionCard from '../components/scan/NutritionCard'
import MacroChart from '../components/scan/MacroChart'
import ConfidenceBar from '../components/scan/ConfidenceBar'
import useImageUpload from '../hooks/useImageUpload'
import useScanResult from '../hooks/useScanResult'
import useScanStore from '../store/scanStore'

export default function ScanPage() {
  const { file, onDrop, reset } = useImageUpload()
  const { scan, loading, error } = useScanResult()
  const result = useScanStore((s) => s.result)
  const previewUrl = useScanStore((s) => s.previewUrl)

  const handleScan = () => scan(file)

  return (
    <div className="max-w-4xl mx-auto px-4 py-10 space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Scan Food</h1>
        <p className="text-gray-500 mt-1">Upload a food photo to get the nutrition breakdown.</p>
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Upload panel */}
        <div className="space-y-4">
          <ImageUploader onDrop={onDrop} previewUrl={previewUrl} />

          <div className="flex gap-3">
            <button
              onClick={handleScan}
              disabled={!file || loading}
              className="btn-primary flex-1"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                  </svg>
                  Analysing...
                </span>
              ) : (
                'Analyse'
              )}
            </button>
            {file && (
              <button
                onClick={reset}
                className="px-4 py-3 rounded-xl border border-gray-200 text-gray-600 hover:bg-gray-50 transition-colors"
              >
                Clear
              </button>
            )}
          </div>

          {error && (
            <div className="rounded-xl bg-red-50 border border-red-100 p-4 text-sm text-red-700">
              {error}
            </div>
          )}
        </div>

        {/* Results panel */}
        <div className="space-y-4">
          {result ? (
            <>
              <NutritionCard result={result} />
              <ConfidenceBar confidence={result.confidence} />
              <MacroChart nutrition={result.nutrition} />
            </>
          ) : (
            <div className="card h-full flex items-center justify-center min-h-48 text-gray-300">
              <div className="text-center space-y-2">
                <div className="text-5xl">🥦</div>
                <p className="text-sm">Results will appear here</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
