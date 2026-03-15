const NUTRIENTS = [
  { key: 'calories',  label: 'Calories',    unit: 'kcal', color: 'bg-orange-100 text-orange-700' },
  { key: 'protein_g', label: 'Protein',     unit: 'g',    color: 'bg-blue-100 text-blue-700'   },
  { key: 'carbs_g',   label: 'Carbs',       unit: 'g',    color: 'bg-yellow-100 text-yellow-700' },
  { key: 'fat_g',     label: 'Fat',         unit: 'g',    color: 'bg-red-100 text-red-700'     },
  { key: 'fiber_g',   label: 'Fiber',       unit: 'g',    color: 'bg-green-100 text-green-700' },
  { key: 'sugar_g',   label: 'Sugar',       unit: 'g',    color: 'bg-pink-100 text-pink-700'   },
]

export default function NutritionCard({ result }) {
  const { food_class, confidence, nutrition } = result
  const label = food_class.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())

  return (
    <div className="card space-y-4">
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">{label}</h2>
          <p className="text-sm text-gray-500 mt-0.5">per 100g serving</p>
        </div>
        <ConfidenceBadge confidence={confidence} />
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
        {NUTRIENTS.map(({ key, label, unit, color }) => (
          <div key={key} className={`rounded-xl p-3 ${color}`}>
            <p className="text-xs font-medium opacity-70">{label}</p>
            <p className="text-xl font-bold mt-1">
              {nutrition[key].toFixed(1)}
              <span className="text-sm font-normal ml-1">{unit}</span>
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}

function ConfidenceBadge({ confidence }) {
  const pct = (confidence * 100).toFixed(1)
  const color = confidence >= 0.85 ? 'bg-green-100 text-green-700' :
                confidence >= 0.60 ? 'bg-yellow-100 text-yellow-700' :
                                     'bg-red-100 text-red-700'
  return (
    <span className={`text-sm font-semibold px-3 py-1 rounded-full ${color}`}>
      {pct}% confidence
    </span>
  )
}
