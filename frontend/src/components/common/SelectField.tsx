import type { SelectHTMLAttributes } from "react"
import { forwardRef } from "react"

interface SelectFieldProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string
  error?: string
  options: { value: string; label: string }[]
}

const SelectField = forwardRef<HTMLSelectElement, SelectFieldProps>(
  ({ className, label, error, options, ...props }, ref) => {
    return (
      <div className="mb-4">
        {label && (
          <label className="block text-sm font-medium text-slate-700 mb-1.5">
            {label}
          </label>
        )}
        <select
          ref={ref}
          className={`block w-full rounded-lg border bg-white px-3 py-2 text-slate-900 focus:outline-none focus:ring-2 focus:ring-brand-500/30 focus:border-brand-500 sm:text-sm transition-colors ${
            error
              ? "border-red-400 focus:ring-red-500/30 focus:border-red-500"
              : "border-slate-300"
          } ${className}`}
          {...props}
        >
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        {error && (
          <p className="mt-1.5 text-sm text-red-600">{error}</p>
        )}
      </div>
    )
  }
)

SelectField.displayName = "SelectField"

export { SelectField }
export default SelectField
