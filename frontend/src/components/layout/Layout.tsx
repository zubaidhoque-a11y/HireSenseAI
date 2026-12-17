import React, { useState } from "react"
import { Navigate, Outlet } from "react-router-dom"
import { useAuthStore } from "../../store/authStore.ts"
import Sidebar from "./Sidebar.tsx"
import Navbar from "./Navbar.tsx"

const Layout: React.FC = () => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const isLoading = useAuthStore((state) => state.isLoading)

  if (isLoading) {
    return null
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  const [collapsed, setCollapsed] = useState(false)

  return (
    <div className="flex min-h-screen w-full bg-slate-100">
      <Sidebar collapsed={collapsed} />

      <div className="flex min-w-0 flex-1 flex-col">
        <Navbar onMenuClick={() => setCollapsed(!collapsed)} />

        <main className="min-w-0 flex-1 p-4 sm:p-6 lg:p-8">
          <div className="mx-auto w-full max-w-[1400px]">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}

export { Layout }
export default Layout
