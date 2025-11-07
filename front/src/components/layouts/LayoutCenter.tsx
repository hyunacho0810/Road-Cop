import { Outlet } from 'react-router-dom'
import Header from '../common/Header'

const LayoutCenter = () => {
  return (
    <div className="page">
      {/* Header */}
      <header>
        <Header />
      </header>
      {/* Main */}
      <main className="page-body-center has-header">
        <Outlet />
      </main>
    </div>
  )
}

export default LayoutCenter
