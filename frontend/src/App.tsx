import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import ProtectedRoute from "./components/routing/ProtectedRoute.tsx"
import PublicRoute from "./components/routing/PublicRoute.tsx"
import Layout from "./components/layout/Layout.tsx"
import Login from "./pages/auth/Login.tsx"
import Register from "./pages/auth/Register.tsx"
import Dashboard from "./pages/Dashboard.tsx"
import Jobs from "./pages/Jobs.tsx"
import Candidates from "./pages/Candidates.tsx"
import Resumes from "./pages/Resumes.tsx"
import Applications from "./pages/Applications.tsx"
import Analytics from "./pages/Analytics.tsx"
import Settings from "./pages/Settings.tsx"
import Matching from "./pages/Matching.tsx"
import Companies from "./pages/Companies.tsx"
import CompanyDetails from "./pages/CompanyDetails.tsx"

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<PublicRoute element={<Login />} />} />
        <Route path="/register" element={<PublicRoute element={<Register />} />} />
        <Route
          element={
            <ProtectedRoute element={<Layout />} />
          }
        >
          <Route path="dashboard" element={<Dashboard />} />
          <Route path="jobs" element={<Jobs />} />
          <Route path="candidates" element={<Candidates />} />
          <Route path="resumes" element={<Resumes />} />
          <Route path="applications" element={<Applications />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="settings" element={<Settings />} />
          <Route path="matching" element={<Matching />} />
          <Route path="companies" element={<Companies />} />
          <Route path="companies/:id" element={<CompanyDetails />} />
        </Route>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
