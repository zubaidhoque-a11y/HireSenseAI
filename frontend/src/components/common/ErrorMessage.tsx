import React from "react"

interface ErrorMessageProps {
  message: string
}

const ErrorMessage: React.FC<ErrorMessageProps> = ({ message }) => {
  return (
    <div className="mb-4 p-3 rounded-md bg-red-50 border border-red-200 text-red-800 text-sm">
      {message}
    </div>
  )
}

export default ErrorMessage
