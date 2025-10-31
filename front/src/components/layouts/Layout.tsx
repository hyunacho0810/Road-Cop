import { Outlet } from 'react-router-dom'
import Header from '../common/Header'

const Layout = () => {
  return (
    <div className="page">
      {/* Header */}
      <header>
        <Header />
      </header>
      {/* Main */}
      <main className="page-body has-header">
        <Outlet />
      </main>
    </div>
  )
}

export default Layout
