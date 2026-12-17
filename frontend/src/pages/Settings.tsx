import { useEffect, useState } from "react"
import { useAuthStore } from "../store/authStore.ts"
import { PageHeader } from "../components/common/PageHeader.tsx"
import { Button } from "../components/common/Button.tsx"
import { InputField } from "../components/common/InputField.tsx"
import { LoadingSpinner } from "../components/common/LoadingSpinner.tsx"
import { userService } from "../services/userService.ts"
import type { UserUpdateInput } from "../types"
import { LogOut, Mail, ShieldCheck } from "lucide-react"

const Settings: React.FC = () => {
  const { user, logout } = useAuthStore()
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")
  const [success, setSuccess] = useState("")

  const [form, setForm] = useState<UserUpdateInput>({})

  const loadProfile = async () => {
    try {
      setLoading(true)
      const data = await userService.getProfile()
      setForm({
        full_name: data.full_name,
        email: data.email,
      })
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(apiErr.response?.data?.detail || "Failed to load profile")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadProfile()
  }, [])

  const handleUpdate = async (e: React.FormEvent) => {
    e.preventDefault()
    setError("")
    setSuccess("")
    setSaving(true)

    try {
      await userService.updateProfile(form)
      setSuccess("Profile updated successfully")
    } catch (err) {
      const apiErr = err as { response?: { data?: { detail?: string } } }
      setError(apiErr.response?.data?.detail || "Failed to update profile")
    } finally {
      setSaving(false)
    }
  }

  const handleLogout = () => {
    logout()
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner />
      </div>
    )
  }

  return (
    <div>
        <PageHeader title="Settings" subtitle="Manage your account" />

        <div className="max-w-2xl">
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center gap-4 mb-6">
              <div className="w-12 h-12 rounded bg-blue-600 flex items-center justify-center text-white font-bold text-xl">
                {user?.full_name.charAt(0).toUpperCase() || "U"}
              </div>
              <div>
                <h2 className="text-lg font-bold text-slate-900">
                  {user?.full_name || "User"}
                </h2>
                <p className="text-sm text-slate-500">{user?.email}</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <div className="bg-slate-50 rounded-lg p-4 border border-slate-200">
                  <div className="flex items-center gap-3 mb-3">
                    <ShieldCheck className="h-5 w-5 text-blue-600" />
                    <span className="text-sm font-medium text-slate-900">
                      Account Role
                    </span>
                  </div>
                  <p className="text-sm text-slate-600">
                    {user?.role || "RECRUITER"}
                  </p>
                </div>
              </div>
              <div>
                <div className="bg-slate-50 rounded-lg p-4 border border-slate-200">
                  <div className="flex items-center gap-3 mb-3">
                    <Mail className="h-5 w-5 text-blue-600" />
                    <span className="text-sm font-medium text-slate-900">
                      Email
                    </span>
                  </div>
                  <p className="text-sm text-slate-600">{user?.email}</p>
                </div>
              </div>
            </div>

            <form onSubmit={handleUpdate} className="mt-8 space-y-4">
              <h3 className="text-lg font-semibold text-slate-900 mb-4">
                Update Profile
              </h3>
              <InputField
                label="Full Name"
                value={form.full_name || ""}
                onChange={(e) =>
                  setForm({ ...form, full_name: e.target.value })
                }
              />
              <InputField
                label="Email"
                type="email"
                value={form.email || ""}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
              />
              {error && (
                <div className="text-sm text-red-600">{error}</div>
              )}
              {success && (
                <div className="text-sm text-green-600">{success}</div>
              )}
              <Button
                type="submit"
                variant="primary"
                isLoading={saving}
              >
                Save Changes
              </Button>
            </form>

            <div className="mt-8 pt-6 border-t border-slate-200">
              <Button
                variant="danger"
                onClick={handleLogout}
              >
                <LogOut size={18} /> Sign Out
              </Button>
            </div>
          </div>
        </div>
    </div>
  )
}

export default Settings
