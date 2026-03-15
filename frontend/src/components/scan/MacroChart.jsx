import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts'

const MACROS = [
  { key: 'protein_g', label: 'Protein', color: '#3b82f6' },
  { key: 'carbs_g',   label: 'Carbs',   color: '#f59e0b' },
  { key: 'fat_g',     label: 'Fat',     color: '#ef4444' },
  { key: 'fiber_g',   label: 'Fiber',   color: '#22c55e' },
]

export default function MacroChart({ nutrition }) {
  const data = MACROS.map(({ key, label, color }) => ({
    name: label,
    value: parseFloat(nutrition[key].toFixed(1)),
    color,
  })).filter((d) => d.value > 0)

  return (
    <div className="card">
      <h3 className="font-semibold text-gray-700 mb-3">Macro Breakdown</h3>
      <ResponsiveContainer width="100%" height={240}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={55}
            outerRadius={90}
            paddingAngle={3}
            dataKey="value"
          >
            {data.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip
            formatter={(value, name) => [`${value}g`, name]}
            contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
          />
          <Legend
            formatter={(value) => <span className="text-sm text-gray-600">{value}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}
