import ErrorPage from '@/pages/Error'
import Header from '../common/Header'

export default function ErrorWithLayout() {
  return (
    <div className="page">
      <header>
        <Header />
      </header>
      <main className="page-body-center has-header">
        <ErrorPage />
      </main>
    </div>
  )
}