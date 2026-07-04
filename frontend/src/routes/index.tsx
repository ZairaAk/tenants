import { Route, Routes } from 'react-router-dom';
import { AuthLayout, MainLayout } from '@/layouts';

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<AuthLayout />}>
        {/* Login route will be added here */}
      </Route>

      <Route element={<MainLayout />}>
        <Route index element={null} />
        {/* Feature routes (dashboard, rooms, tenants, etc.) will be added here */}
      </Route>
    </Routes>
  );
}
