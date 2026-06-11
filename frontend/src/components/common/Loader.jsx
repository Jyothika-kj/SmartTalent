export const Loader = ({ fullScreen = false }) => {
  const spinnerContent = (
    <div className="flex flex-col items-center justify-center">
      <div className="w-12 h-12 border-4 border-gray-200 border-t-secondary-teal rounded-full animate-spin"></div>
      <p className="mt-4 text-gray-600 font-body">Loading...</p>
    </div>
  )

  if (fullScreen) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        {spinnerContent}
      </div>
    )
  }

  return (
    <div className="flex items-center justify-center py-12">
      {spinnerContent}
    </div>
  )
}
