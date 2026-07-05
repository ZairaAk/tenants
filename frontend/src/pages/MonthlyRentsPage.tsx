import { useEffect, useState } from 'react';
import { apiClient } from '@/api';
import StatusBadge from '@/components/common/StatusBadge';
import { MonthlyRent, Payment, Room, Tenant } from '@/types';
import { formatCurrency, formatDate } from '@/utils';

export default function MonthlyRentsPage() {
  const [rents, setRents] = useState<MonthlyRent[]>([]);
  const [tenants, setTenants] = useState<Record<number, Tenant>>({});
  const [rooms, setRooms] = useState<Record<number, Room>>({});
  const [payments, setPayments] = useState<Record<number, Payment[]>>({});

  useEffect(() => {
    async function loadData() {
      const [rentResponse, tenantsResponse, roomsResponse] = await Promise.all([
        apiClient.get<MonthlyRent[]>('/monthly-rents'),
        apiClient.get<Tenant[]>('/tenants?active_only=true'),
        apiClient.get<Room[]>('/rooms?active_only=true'),
      ]);
      setRents(rentResponse.data);
      setTenants(Object.fromEntries(tenantsResponse.data.map((tenant: Tenant) => [tenant.id, tenant])));
      setRooms(Object.fromEntries(roomsResponse.data.map((room: Room) => [room.id, room])));

      const paymentMap: Record<number, Payment[]> = {};
      for (const rent of rentResponse.data) {
        const response = await apiClient.get<Payment[]>(`/payments?monthly_rent_id=${rent.id}`);
        paymentMap[rent.id] = response.data;
      }
      setPayments(paymentMap);
    }

    void loadData();
  }, []);

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Monthly rent</p>
            <h2 className="text-2xl font-semibold text-gray-900">Rent records</h2>
          </div>
          <button type="button" className="rounded-2xl bg-gray-900 px-5 py-3 text-sm font-semibold text-white" onClick={() => void apiClient.post('/monthly-rents/generate')}>Generate current month</button>
        </div>
      </div>

      <div className="space-y-4">
        {rents.map((rent) => (
          <div key={rent.id} className="rounded-3xl border border-gray-200 bg-white p-5 shadow-sm">
            <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
              <div>
                <p className="text-lg font-semibold text-gray-900">{tenants[rent.tenant_id]?.name ?? `Tenant ${rent.tenant_id}`}</p>
                <p className="text-sm text-gray-600">Room {rooms[rent.room_id]?.room_number ?? rent.room_id} • {rent.year}-{rent.month.toString().padStart(2, '0')}</p>
              </div>
              <div className="flex flex-wrap gap-3">
                <StatusBadge status={rent.status} label={rent.status} />
                <div className="rounded-full bg-gray-100 px-3 py-1 text-sm font-medium text-gray-700">Due {rent.due_date ? formatDate(rent.due_date) : '—'}</div>
              </div>
            </div>
            <div className="mt-4 grid gap-3 md:grid-cols-3">
              <div className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                <p className="text-sm text-gray-500">Amount due</p>
                <p className="mt-1 text-lg font-semibold text-gray-900">{formatCurrency(rent.amount_due)}</p>
              </div>
              <div className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                <p className="text-sm text-gray-500">Paid</p>
                <p className="mt-1 text-lg font-semibold text-gray-900">{formatCurrency(rent.amount_paid)}</p>
              </div>
              <div className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                <p className="text-sm text-gray-500">Payment history</p>
                <p className="mt-1 text-lg font-semibold text-gray-900">{payments[rent.id]?.length ?? 0} entries</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
