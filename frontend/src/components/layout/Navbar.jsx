import { Link, NavLink } from 'react-router-dom'

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div className="max-w-5xl mx-auto px-4 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-bold text-xl text-primary-700">
          <span className="text-2xl">🥗</span>
          <span>NutriScan</span>
        </Link>
        <div className="flex items-center gap-6">
          {[
            { to: '/',        label: 'Home'    },
            { to: '/scan',    label: 'Scan'    },
            { to: '/history', label: 'History' },
          ].map(({ to, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `text-sm font-medium transition-colors ${
                  isActive
                    ? 'text-primary-700 border-b-2 border-primary-600 pb-0.5'
                    : 'text-gray-500 hover:text-gray-900'
                }`
              }
            >
              {label}
            </NavLink>
          ))}
        </div>
      </div>
    </nav>
  )
}
