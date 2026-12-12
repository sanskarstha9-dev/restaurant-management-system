import { Route, Routes } from 'react-router'
import ProtectedRoute from './auth/ProtectedRoute.jsx'
import AppLayout from './components/AppLayout.jsx'
import PlaceholderPage from './components/PlaceholderPage.jsx'
import HomePage from './pages/HomePage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import MenuPage from './pages/MenuPage.jsx'
import MenuQrPage from './pages/MenuQrPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import OrderPage from './pages/staff/OrderPage.jsx'
import StaffArea from './pages/staff/StaffArea.jsx'
import TablesPage from './pages/staff/TablesPage.jsx'

// All the pages of the app. Each placeholder is replaced by the real
// page on its day in the plan.
export default function App() {
  return (
    <Routes>
      {/* Public pages, no login */}
      <Route path="/" element={<HomePage />} />
      <Route path="/menu" element={<MenuPage />} />
      <Route path="/login" element={<LoginPage />} />

      {/* Tables screen: the shared staff login */}
      <Route element={<ProtectedRoute roles={['STAFF']} />}>
        <Route element={<AppLayout />}>
          <Route path="/staff" element={<StaffArea />}>
            <Route index element={<TablesPage />} />
            <Route path="tables/:tableId" element={<OrderPage />} />
          </Route>
        </Route>
      </Route>

      {/* Kitchen and Bar screens: any login */}
      <Route element={<ProtectedRoute roles={['STAFF', 'CASHIER', 'OWNER']} />}>
        <Route element={<AppLayout />}>
          <Route path="/kitchen" element={<PlaceholderPage title="Kitchen" />} />
          <Route path="/bar" element={<PlaceholderPage title="Bar" />} />
        </Route>
      </Route>

      {/* The owner can do everything the cashier can */}
      <Route element={<ProtectedRoute roles={['CASHIER', 'OWNER']} />}>
        <Route element={<AppLayout />}>
          <Route path="/cashier" element={<PlaceholderPage title="Cashier" />} />
          <Route path="/menu-qr" element={<MenuQrPage />} />
        </Route>
      </Route>

      <Route element={<ProtectedRoute roles={['OWNER']} />}>
        <Route element={<AppLayout />}>
          <Route path="/owner" element={<PlaceholderPage title="Owner" />} />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}
