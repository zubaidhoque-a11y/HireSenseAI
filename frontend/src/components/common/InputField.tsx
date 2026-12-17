import type { InputHTMLAttributes } from "react"
import { forwardRef } from "react"

interface InputFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string
  error?: string
  type?: "text" | "email" | "password" | "number" | "url"
}

const InputField = forwardRef<HTMLInputElement, InputFieldProps>(
  ({ className, label, error, type = "text", ...props }, ref) => {
    return (
      <div className="mb-4">
        {label && (
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            {label}
          </label>
        )}
        <input
          ref={ref}
          type={type}
          className={`block w-full rounded-lg border bg-white px-3 py-2 text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-brand-500/30 focus:border-brand-500 sm:text-sm transition-colors ${
            error
              ? "border-red-400 focus:ring-red-500/30 focus:border-red-500"
              : "border-slate-300"
          } ${className}`}
          {...props}
        />
        {error && (
          <p className="mt-1.5 text-sm text-red-600">{error}</p>
        )}
      </div>
    )
  }
)

InputField.displayName = "InputField"

export { InputField }
export default InputField
