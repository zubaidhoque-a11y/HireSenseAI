import { useState } from "react"
import { Bell, Search, User, Menu } from "lucide-react"

interface NavbarProps {
  onMenuClick: () => void
}

const Navbar: React.FC<NavbarProps> = ({ onMenuClick }) => {
  const [mobileUserMenu, setMobileUserMenu] = useState(false)

  return (
    <header className="h-16 border-b border-slate-200 bg-white">
      <div className="flex items-center justify-between px-4">
        <div className="flex items-center gap-4">
          <button
            onClick={onMenuClick}
            className="md:hidden text-slate-600 hover:text-slate-900"
          >
            <Menu size={20} />
          </button>
          <div className="hidden md:block relative">
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <Search className="h-4 w-4 text-slate-400 pointer-events-none" />
            </div>
            <input
              type="text"
              placeholder="Search..."
              className="pl-9 pr-3 py-1.5 border border-slate-300 rounded-md text-sm bg-slate-50 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 w-64"
            />
          </div>
        </div>

        <div className="flex items-center gap-4">
          <button className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-md text-sm font-medium text-slate-600 bg-slate-50 border border-slate-200 hover:bg-slate-100">
            <Bell size={16} />
            <span className="hidden sm:inline">Notifications</span>
          </button>

          <div className="relative">
            <button
              onClick={() => setMobileUserMenu(!mobileUserMenu)}
              className="flex items-center gap-2 px-3 py-1.5 rounded-md text-sm font-medium text-slate-600 hover:bg-slate-100 focus:outline-none"
            >
              <User className="h-5 w-5" />
              <span className="hidden sm:inline">Profile</span>
              <span className="ml-1 text-xs text-slate-400">▾</span>
            </button>

            {mobileUserMenu && (
              <div className="absolute right-0 mt-2 w-48 bg-white border border-slate-200 rounded-lg shadow-lg py-1 z-50">
                <button
                  onClick={() => {
                    window.location.href = "/login"
                  }}
                  className="w-full text-left px-4 py-2 text-sm text-slate-700 hover:bg-slate-50"
                >
                  Sign out
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  )
}

export default Navbar
