import { Link } from 'react-router-dom'

const FEATURES = [
  { icon: '📸', title: 'Snap & Upload', desc: 'Drag-drop or take a photo of any food.' },
  { icon: '🤖', title: 'AI Analysis',  desc: 'MobileNetV2 + multi-task model identifies the food and estimates macros.' },
  { icon: '📊', title: 'Full Breakdown', desc: 'Get calories, protein, carbs, fat, fiber, and sugar per 100g.' },
  { icon: '📜', title: 'Scan History', desc: 'Review all past scans with full nutrition details.' },
]

export default function HomePage() {
  return (
    <div className="max-w-5xl mx-auto px-4 py-16 space-y-20">
      {/* Hero */}
      <section className="text-center space-y-6">
        <h1 className="text-5xl font-extrabold text-gray-900 leading-tight">
          Know what's in your{' '}
          <span className="text-primary-600">food</span>
        </h1>
        <p className="text-xl text-gray-500 max-w-xl mx-auto">
          Upload a food photo and get an instant AI-powered macro breakdown — calories, protein, carbs, fat, and more.
        </p>
        <Link to="/scan" className="btn-primary text-base px-8 py-4">
          Scan Food Now
        </Link>
      </section>

      {/* Features */}
      <section>
        <h2 className="text-2xl font-bold text-center text-gray-800 mb-10">How it works</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {FEATURES.map(({ icon, title, desc }) => (
            <div key={title} className="card text-center space-y-3">
              <span className="text-4xl">{icon}</span>
              <h3 className="font-semibold text-gray-800">{title}</h3>
              <p className="text-sm text-gray-500">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="bg-primary-50 rounded-3xl p-10 text-center space-y-4">
        <h2 className="text-2xl font-bold text-primary-900">Ready to analyse your meal?</h2>
        <p className="text-primary-700">101 food categories supported, powered by Food-101.</p>
        <Link to="/scan" className="btn-primary">Get Started</Link>
      </section>
    </div>
  )
}
