import { useState } from "react"
import { useNavigate } from "react-router-dom"
import {
  LayoutDashboard,
  Briefcase,
  Users,
  FileText,
  BarChart3,
  Settings,
  LogOut,
  Menu,
  Upload,
  Building2,
} from "lucide-react"
import { useAuthStore } from "../../store/authStore.ts"

const NAV_ITEMS = [
  { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Jobs", href: "/jobs", icon: Briefcase },
  { name: "Candidates", href: "/candidates", icon: Users },
  { name: "Resumes", href: "/resumes", icon: Upload },
  { name: "Applications", href: "/applications", icon: FileText },
  { name: "Analytics", href: "/analytics", icon: BarChart3 },
  { name: "Companies", href: "/companies", icon: Building2 },
  { name: "Settings", href: "/settings", icon: Settings },
]

interface SidebarProps {
  collapsed: boolean
}

const SidebarContent: React.FC<{ onNavigate?: () => void }> = ({ onNavigate }) => {
  const { logout } = useAuthStore()
  const navigate = useNavigate()

  return (
    <>
      {/* Brand */}
      <div className="flex h-16 shrink-0 items-center justify-between px-4 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600">
            <span className="text-sm font-bold text-white">H</span>
          </div>
          <span className="text-base font-bold tracking-tight text-white">
            HireSense AI
          </span>
        </div>
        <button
          onClick={() => setCollapsedForMobile?.()}
          className="text-slate-400 hover:text-white md:hidden"
          aria-label="Close menu"
        >
          <Menu size={18} />
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon
          const isActive = window.location.pathname === item.href
          return (
            <button
              key={item.name}
              onClick={() => {
                onNavigate?.()
                navigate(item.href)
              }}
              className={`flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? "bg-brand-600/20 text-blue-100 border-r-2 border-brand-500"
                  : "text-slate-300 hover:bg-slate-800 hover:text-white"
              }`}
            >
              <Icon size={18} />
              {item.name}
            </button>
          )
        })}
      </nav>

      {/* Sign out */}
      <div className="shrink-0 p-3">
        <button
          onClick={logout}
          className="flex w-full items-center gap-3 rounded-lg border border-red-500/30 px-3 py-2.5 text-sm font-medium text-red-300 transition-colors hover:bg-red-500/10"
        >
          <LogOut size={18} />
          Sign out
        </button>
      </div>
    </>
  )
}

// Referenced in the brand area; kept minimal to avoid circular state plumbing.
let setCollapsedForMobile: (() => void) | undefined = undefined

const Sidebar: React.FC<SidebarProps> = ({ collapsed }) => {
  const [mobileOpen, setMobileOpen] = useState(false)
  setCollapsedForMobile = () => setMobileOpen(false)

  return (
    <>
      {/* Mobile backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/40 md:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Desktop sidebar: in-flow flex child (no `fixed`, no content padding offset). */}
      <aside
        className={`w-64 shrink-0 flex-shrink-0 flex-col border-r border-slate-800 bg-slate-900 text-white md:flex ${
          collapsed ? "md:w-16" : "md:w-64"
        }`}
      >
        <SidebarContent />
      </aside>

      {/* Mobile sidebar: fixed drawer overlay. */}
      <div
        className={`fixed inset-y-0 left-0 z-30 w-64 transform flex-col border-r border-slate-800 bg-slate-900 text-white transition-transform duration-300 md:hidden ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <SidebarContent onNavigate={() => setMobileOpen(false)} />
      </div>
    </>
  )
}

export default Sidebar
