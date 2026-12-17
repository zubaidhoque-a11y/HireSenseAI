import React from "react"

interface PaginationProps {
  currentPage: number
  totalPages: number
  onPageChange: (page: number) => void
}

const Pagination: React.FC<PaginationProps> = ({
  currentPage,
  totalPages,
  onPageChange,
}) => {
  if (totalPages <= 1) return null

  const pages = Array.from({ length: totalPages }, (_, i) => i + 1)

  return (
    <div className="flex items-center justify-between mt-4">
      <div>
        <button
          onClick={() => onPageChange(Math.max(1, currentPage - 1))}
          disabled={currentPage === 1}
          className="px-3 py-1 rounded-md border border-slate-300 text-sm font-medium text-slate-700 disabled:opacity-50 disabled:pointer-events-none hover:bg-slate-50"
        >
          Previous
        </button>
      </div>
      <div className="flex gap-1">
        {pages.map((page) => (
          <button
            key={page}
            onClick={() => onPageChange(page)}
            className={`w-8 h-8 rounded-md text-sm font-medium flex items-center justify-center ${
              page === currentPage
                ? "bg-blue-600 text-white"
                : "bg-white text-slate-700 border border-slate-300 hover:bg-slate-50"
            }`}
          >
            {page}
          </button>
        ))}
      </div>
      <div>
        <button
          onClick={() => onPageChange(Math.min(totalPages, currentPage + 1))}
          disabled={currentPage === totalPages}
          className="px-3 py-1 rounded-md border border-slate-300 text-sm font-medium text-slate-700 disabled:opacity-50 disabled:pointer-events-none hover:bg-slate-50"
        >
          Next
        </button>
      </div>
    </div>
  )
}

export default Pagination
