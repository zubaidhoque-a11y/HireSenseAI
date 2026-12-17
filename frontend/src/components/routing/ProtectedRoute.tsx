import type { ReactElement } from "react"
import { Navigate, useLocation } from "react-router-dom"
import { useAuthStore } from "../../store/authStore.ts"

interface ProtectedRouteProps {
  element: ReactElement
}

/**
 * Guards authenticated routes.
 * - While auth state is still loading (hydration), renders nothing.
 * - If authenticated, renders the requested element.
 * - Otherwise redirects to /login (replacing the current entry) preserving the intended destination.
 */
const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ element }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  const isLoading = useAuthStore((state) => state.isLoading)
  const location = useLocation()

  if (isLoading) {
    return null
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  }

  return element
}

export default ProtectedRoute
