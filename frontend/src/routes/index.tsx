import { Navigate, Route, Routes } from 'react-router-dom';
import { AuthLayout, MainLayout } from '@/layouts';
import {
  CalendarPage,
  DashboardPage,
  MonthlyRentsPage,
  ReportsPage,
  RoomDetailPage,
  RoomsPage,
  SearchPage,
  TenantsPage,
} from '@/pages';

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<div className="text-center text-gray-700">Login screen placeholder</div>} />
      </Route>

      <Route element={<MainLayout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/rooms" element={<RoomsPage />} />
        <Route path="/rooms/:roomId" element={<RoomDetailPage />} />
        <Route path="/tenants" element={<TenantsPage />} />
        <Route path="/monthly-rents" element={<MonthlyRentsPage />} />
        <Route path="/calendar" element={<CalendarPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/search" element={<SearchPage />} />
      </Route>
    </Routes>
  );
}
