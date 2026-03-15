import { useEffect, useState } from 'react'
import { getScanHistory, deleteScan } from '../services/api'

function formatDate(iso) {
  return new Date(iso).toLocaleString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function formatLabel(foodClass) {
  return foodClass.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
}

export default function HistoryPage() {
  const [data, setData]     = useState(null)
  const [page, setPage]     = useState(1)
  const [loading, setLoading] = useState(true)
  const [error, setError]   = useState(null)

  const load = async (p = page) => {
    setLoading(true)
    setError(null)
    try {
      const res = await getScanHistory(p, 10)
      setData(res.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load(page) }, [page]) // eslint-disable-line

  const handleDelete = async (id) => {
    if (!confirm('Delete this scan?')) return
    try {
      await deleteScan(id)
      load(page)
    } catch (err) {
      alert(err.message)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-10 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Scan History</h1>
        <p className="text-gray-500 mt-1">All your previous food scans.</p>
      </div>

      {loading && <p className="text-gray-400">Loading...</p>}
      {error   && <p className="text-red-500">{error}</p>}

      {data && (
        <>
          {data.items.length === 0 ? (
            <div className="card text-center py-16 text-gray-300">
              <div className="text-5xl mb-3">📭</div>
              <p>No scans yet. Try scanning a food photo!</p>
            </div>
          ) : (
            <div className="space-y-3">
              {data.items.map((item) => (
                <div key={item.id} className="card flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3">
                      <h3 className="font-semibold text-gray-900">{formatLabel(item.food_class)}</h3>
                      <span className="text-xs bg-gray-100 text-gray-500 px-2 py-0.5 rounded-full">
                        {(item.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                    <p className="text-xs text-gray-400 mt-0.5">{formatDate(item.scanned_at)}</p>
                    <div className="mt-2 flex flex-wrap gap-2 text-xs">
                      {[
                        ['Calories', item.nutrition.calories, 'kcal'],
                        ['Protein',  item.nutrition.protein_g, 'g'],
                        ['Carbs',    item.nutrition.carbs_g,   'g'],
                        ['Fat',      item.nutrition.fat_g,     'g'],
                      ].map(([label, val, unit]) => (
                        <span key={label} className="bg-gray-50 border border-gray-100 px-2 py-1 rounded-lg text-gray-600">
                          <b>{label}:</b> {val.toFixed(1)}{unit}
                        </span>
                      ))}
                    </div>
                  </div>
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="text-gray-300 hover:text-red-400 transition-colors mt-1 flex-shrink-0"
                    title="Delete"
                  >
                    ✕
                  </button>
                </div>
              ))}
            </div>
          )}

          {/* Pagination */}
          {data.total_pages > 1 && (
            <div className="flex items-center justify-center gap-3 pt-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="px-4 py-2 rounded-xl border border-gray-200 text-sm disabled:opacity-40 hover:bg-gray-50 transition-colors"
              >
                ← Prev
              </button>
              <span className="text-sm text-gray-500">{page} / {data.total_pages}</span>
              <button
                onClick={() => setPage((p) => Math.min(data.total_pages, p + 1))}
                disabled={page === data.total_pages}
                className="px-4 py-2 rounded-xl border border-gray-200 text-sm disabled:opacity-40 hover:bg-gray-50 transition-colors"
              >
                Next →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
