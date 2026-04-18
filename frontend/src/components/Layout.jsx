import { Outlet, Link, useLocation } from 'react-router-dom'
import {
  Home,
  MapPin,
  BarChart3,
  Settings,
  Droplets,
  Bell
} from 'lucide-react'

export default function Layout() {
  const location = useLocation()

  const navItems = [
    { path: '/', icon: Home, label: 'Dashboard' },
    { path: '/locations', icon: MapPin, label: 'Locations' },
    { path: '/analytics', icon: BarChart3, label: 'Analytics' },
    { path: '/settings', icon: Settings, label: 'Settings' },
  ]

  return (
    <div className="min-h-screen text-black font-sans">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 border-r-2 border-black bg-white hidden lg:block z-50">
        <div className="p-6">
          <div className="flex items-center gap-3 mb-10 border-b-2 border-black pb-4">
            <div className="bg-black p-2">
              <Droplets className="w-8 h-8 text-white" strokeWidth={2} />
            </div>
            <div>
              <h1 className="text-black font-semibold uppercase text-xl leading-none">Air Quality</h1>
              <p className="text-black font-medium uppercase text-[10px] tracking-widest mt-1">System</p>
            </div>
          </div>

          <nav className="space-y-4">
            {navItems.map((item) => {
              const Icon = item.icon
              const isActive = location.pathname === item.path

              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-4 px-4 py-3 border-2 transition-transform duration-200 uppercase font-semibold tracking-wider text-sm ${
                    isActive
                      ? 'bg-black text-white border-black shadow-[4px_4px_0_0_rgba(0,0,0,1)] translate-x-1 -translate-y-1'
                      : 'bg-white text-black border-transparent hover:border-black hover:shadow-[4px_4px_0_0_rgba(0,0,0,1)] hover:-translate-y-1 hover:translate-x-1'
                  }`}
                >
                  <Icon className="w-5 h-5" strokeWidth={2} />
                  <span>{item.label}</span>
                </Link>
              )
            })}
          </nav>
        </div>

        {/* Alert Status in Sidebar */}
        <div className="absolute bottom-0 left-0 right-0 p-6">
          <div className="bg-white border-2 border-black p-4 shadow-[4px_4px_0_0_rgba(0,0,0,1)] hover:bg-black hover:text-white group transition-colors cursor-pointer">
            <div className="flex items-center gap-2 mb-2 font-semibold uppercase text-xs">
              <Bell className="w-4 h-4 group-hover:text-white" strokeWidth={2} />
              <span>Alert Status</span>
            </div>
            <div className="font-semibold uppercase text-sm">No Active Alerts</div>
          </div>
        </div>
      </aside>

      {/* Mobile Navigation */}
      <nav className="fixed bottom-0 left-0 right-0 bg-white border-t-2 border-black lg:hidden z-50">
        <div className="flex justify-around py-3">
          {navItems.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.path

            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex flex-col items-center p-2 uppercase font-semibold transition-all ${
                  isActive
                    ? 'text-black border-none'
                    : 'text-gray-400 hover:text-black'
                }`}
              >
                <Icon className="w-6 h-6 mb-1" strokeWidth={isActive ? 3 : 2} />
                <span className="text-[10px] tracking-wider">{item.label}</span>
              </Link>
            )
          })}
        </div>
      </nav>

      {/* Main Content */}
      <main className="lg:ml-64 min-h-screen pb-20 lg:pb-8 flex flex-col">
        {/* Header */}
        <header className="sticky top-0 z-40 bg-white border-b-2 border-black shadow-sm">
          <div className="px-4 py-6 lg:px-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-black font-semibold text-2xl uppercase tracking-tighter">
                {location.pathname === '/' ? 'Dashboard Overview' : location.pathname.slice(1)}
              </h2>
              <p className="text-black font-medium uppercase text-xs tracking-widest mt-1">
                {new Date().toLocaleDateString('en-US', {
                  weekday: 'short',
                  year: 'numeric',
                  month: 'short',
                  day: 'numeric'
                })}
              </p>
            </div>

            <div className="flex items-center gap-4">
              <button onClick={() => window.location.reload()} className="bg-white hover:bg-black text-black hover:text-white border-2 border-black font-semibold uppercase text-xs px-6 py-3 transition-colors shadow-[4px_4px_0_0_rgba(0,0,0,1)] hover:shadow-none hover:translate-x-1 hover:translate-y-1">
                Refresh Data
              </button>
              <div className="hidden sm:flex w-12 h-12 border-2 border-black items-center justify-center text-black font-semibold text-lg bg-white shadow-[4px_4px_0_0_rgba(0,0,0,1)]">
                AQ
              </div>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <div className="flex-1 p-4 lg:p-8 bg-transparent">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
