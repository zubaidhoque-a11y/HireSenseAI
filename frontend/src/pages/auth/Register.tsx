import { useState } from "react"
import { authService } from "../../services/authService.ts"
import { userService } from "../../services/userService.ts"
import { useAuthStore } from "../../store/authStore.ts"
import Button from "../../components/common/Button.tsx"
import InputField from "../../components/common/InputField.tsx"

const Register: React.FC = () => {
  const setAuth = useAuthStore((state) => state.setAuth)
const login = useAuthStore((state) => state.login)
  const [fullName, setFullName] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [confirmPassword, setConfirmPassword] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState("")

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")

    if (password !== confirmPassword) {
      setError("Passwords do not match")
      return
    }

    setIsLoading(true)

    // Clear any stale auth data before registering.
    localStorage.removeItem("hire_sense_token")
    localStorage.removeItem("hire_sense_user")

    try {
      // 1) Create the account. Backend returns { id, email, role, message } with NO token.
      await authService.register({
        full_name: fullName,
        email,
        password,
        role: "RECRUITER",
      })

      // 2) Immediately sign in to obtain an access token (register does not return one).
      const { access_token } = await authService.login({ email, password })

      // 3) Persist the token immediately so the profile request is authenticated.
      localStorage.setItem("hire_sense_token", access_token)

      // 4) Fetch the profile (now sends Bearer token). If this fails, still
      //    consider registration successful — the token is valid.
      try {
        const profile = await userService.getProfile()
        setAuth(profile, access_token)
      } catch {
        login(access_token)
      }
      // PublicRoute detects isAuthenticated and redirects to /dashboard automatically.
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string; message?: string } } }
      setError(
        apiErr.response?.data?.detail ||
          apiErr.response?.data?.message ||
          "Registration failed. Please try again."
      )
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50">
      <div className="w-full max-w-md p-4 sm:p-6">
        <div className="text-center mb-8">
          <div className="w-12 h-12 rounded bg-blue-600 flex items-center justify-center mx-auto mb-4">
            <span className="text-white font-bold">H</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900">Create account</h1>
          <p className="text-sm text-slate-600">Join HireSense AI as a recruiter</p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <form onSubmit={handleSubmit} className="space-y-4">
            <InputField
              label="Full Name"
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              error={error.includes("name") ? error : undefined}
              required
            />
            <InputField
              label="Email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              error={error.includes("email") ? error : undefined}
              required
            />
            <InputField
              label="Password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              error={error.includes("password") ? error : undefined}
              required
            />
            <InputField
              label="Confirm Password"
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              error={error.includes("confirm") ? error : undefined}
              required
            />
            {error && <div className="text-sm text-red-600">{error}</div>}
            <Button
              type="submit"
              variant="primary"
              isLoading={isLoading}
              className="w-full"
            >
              Create account
            </Button>
          </form>

          <div className="mt-6 pt-4 border-t border-slate-200">
            <p className="text-sm text-slate-600 text-center">
              Already have an account?{" "}
              <a
                href="/login"
                className="text-blue-600 hover:text-blue-700 font-medium"
              >
                Sign in
              </a>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Register
