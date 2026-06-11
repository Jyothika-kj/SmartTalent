import { Sidebar } from './Sidebar'
import { Navbar } from './Navbar'
import { BottomNav } from './BottomNav'

export const AppLayout = ({ children }) => {
  return (
    <div className="flex flex-col md:flex-row min-h-screen bg-bg">
      <Sidebar />
      <div className="flex-1 flex flex-col pb-20 md:pb-0">
        <Navbar />
        <main className="flex-1 p-4 md:p-6">
          {children}
        </main>
      </div>
      <BottomNav />
    </div>
  )
}
