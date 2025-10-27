import { Outlet } from 'react-router-dom'

const Layout = () => {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header */}
      <header className="bg-white shadow flex-shrink-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900">Road-Cop</h1>
        </div>
      </header>
      {/* Main */}
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8 flex-grow flex justify-center items-center">
        <Outlet />
      </main>
      {/* Footer */}
      <footer className="bg-white shadow flex-shrink-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <p className="text-gray-500 text-sm">© 2025 Road-Cop. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}

export default Layout
