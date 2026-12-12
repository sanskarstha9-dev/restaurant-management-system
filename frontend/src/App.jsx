import { Route, Routes } from 'react-router'
import PlaceholderPage from './components/PlaceholderPage.jsx'
import HomePage from './pages/HomePage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'

// All the pages of the app. Each placeholder is replaced by the real
// page on its day in the plan.
export default function App() {
  return (
    <Routes>
      {/* Public pages, no login */}
      <Route path="/" element={<HomePage />} />
      <Route path="/menu" element={<PlaceholderPage title="Menu" />} />
      <Route path="/login" element={<PlaceholderPage title="Login" />} />

      {/* Pages that will need a login */}
      <Route path="/staff" element={<PlaceholderPage title="Tables" />} />
      <Route path="/kitchen" element={<PlaceholderPage title="Kitchen" />} />
      <Route path="/bar" element={<PlaceholderPage title="Bar" />} />
      <Route path="/cashier" element={<PlaceholderPage title="Cashier" />} />
      <Route path="/owner" element={<PlaceholderPage title="Owner" />} />

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}
