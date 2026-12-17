import type { ReactElement } from "react"
import { Navigate } from "react-router-dom"
import { useAuthStore } from "../../store/authStore.ts"

interface PublicRouteProps {
  element: ReactElement
}

/**
 * Guards public (auth) routes.
 * - While auth state is still loading (hydration), renders nothing.
 * - If NOT authenticated, renders the requested element (login/register).
 * - If authenticated, redirects to /dashboard (replacing the current entry).
 */
const PublicRoute: React.FC<PublicRouteProps> = ({ element }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const isLoading = useAuthStore((state) => state.isLoading)

  if (isLoading) {
    return null
  }

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return element
}

export default PublicRoute
