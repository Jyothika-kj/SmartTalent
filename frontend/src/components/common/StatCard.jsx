export const StatCard = ({ title, value, icon, color = 'primary' }) => {
  const colors = {
    primary: 'bg-primary-navy',
    secondary: 'bg-secondary-teal',
    green: 'bg-green-500',
    yellow: 'bg-yellow-500',
    red: 'bg-red-500',
    blue: 'bg-blue-500',
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-gray-600 text-sm font-body">{title}</p>
          <p className="text-3xl font-bold text-primary-navy mt-2">{value}</p>
        </div>
        {icon && (
          <div className={`${colors[color]} text-white p-4 rounded-xl`}>
            <span className="material-symbols-outlined text-4xl">{icon}</span>
          </div>
        )}
      </div>
    </div>
  )
}
