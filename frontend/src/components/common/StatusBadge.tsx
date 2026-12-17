import React from "react"

interface StatusBadgeProps {
  status: string
}

const STATUS_COLORS: Record<string, string> = {
  DRAFT: "bg-yellow-100 text-yellow-800 border-yellow-200",
  ACTIVE: "bg-green-100 text-green-800 border-green-200",
  CLOSED: "bg-slate-100 text-slate-800 border-slate-200",
  PENDING: "bg-blue-100 text-blue-800 border-blue-200",
  REVIEWED: "bg-indigo-100 text-indigo-800 border-indigo-200",
  SHORTLISTED: "bg-purple-100 text-purple-800 border-purple-200",
  REJECTED: "bg-red-100 text-red-800 border-red-200",
  HIRED: "bg-emerald-100 text-emerald-800 border-emerald-200",
}

const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const colorClass = STATUS_COLORS[status] || "bg-slate-100 text-slate-600 border-slate-200"
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded text-xs font-medium border ${colorClass}`}>
      {status}
    </span>
  )
}

export { StatusBadge }
export default StatusBadge
