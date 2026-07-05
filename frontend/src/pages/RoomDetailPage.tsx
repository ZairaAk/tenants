import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { apiClient } from '@/api';
import { MonthlyRent, Occupancy, Room, Tenant } from '@/types';
import { formatCurrency, formatDate, getFloorLabel } from '@/utils';

export default function RoomDetailPage() {
  const { roomId } = useParams();
  const [room, setRoom] = useState<Room | null>(null);
  const [occupancies, setOccupancies] = useState<Occupancy[]>([]);
  const [rents, setRents] = useState<MonthlyRent[]>([]);
  const [tenants, setTenants] = useState<Record<number, Tenant>>({});

  useEffect(() => {
    async function loadData() {
      if (!roomId) return;
      const [roomResponse, occupancyResponse, rentResponse] = await Promise.all([
        apiClient.get<Room>(`/rooms/${roomId}`),
        apiClient.get<Occupancy[]>(`/occupancies?room_id=${roomId}`),
        apiClient.get<MonthlyRent[]>(`/monthly-rents?room_id=${roomId}`),
      ]);
      setRoom(roomResponse.data);
      setOccupancies(occupancyResponse.data);
      setRents(rentResponse.data);

      const tenantIds = Array.from(new Set(occupancyResponse.data.map((item: Occupancy) => item.tenant_id)));
      const tenantResponses = await Promise.all(tenantIds.map((id: number) => apiClient.get<Tenant>(`/tenants/${id}`)));
      const tenantMap = Object.fromEntries(tenantResponses.map((response) => [response.data.id, response.data]));
      setTenants(tenantMap);
    }

    void loadData();
  }, [roomId]);

  if (!room) {
    return <div className="rounded-3xl border border-gray-200 bg-white p-6">Loading room…</div>;
  }

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <Link to="/rooms" className="text-sm font-medium text-blue-600">← Back to rooms</Link>
        <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Room details</p>
            <h2 className="text-2xl font-semibold text-gray-900">Room {room.room_number}</h2>
          </div>
          <div className="rounded-full bg-gray-100 px-4 py-2 text-sm font-medium text-gray-700">{room.room_type} • {getFloorLabel(room.floor)}</div>
        </div>
        <div className="mt-6 grid gap-4 md:grid-cols-3">
          <div className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
            <p className="text-sm text-gray-500">Monthly rent</p>
            <p className="mt-2 text-xl font-semibold text-gray-900">{formatCurrency(room.monthly_rent)}</p>
          </div>
          <div className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
            <p className="text-sm text-gray-500">Status</p>
            <p className="mt-2 text-xl font-semibold text-gray-900">{room.is_active ? 'Active' : 'Inactive'}</p>
          </div>
          <div className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
            <p className="text-sm text-gray-500">Notes</p>
            <p className="mt-2 text-sm text-gray-700">{room.notes ?? 'No notes'}</p>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-gray-900">Occupancy history</h3>
          <div className="mt-4 space-y-3">
            {occupancies.map((occupancy) => (
              <div key={occupancy.id} className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                <p className="font-semibold text-gray-900">{tenants[occupancy.tenant_id]?.name ?? `Tenant ${occupancy.tenant_id}`}</p>
                <p className="text-sm text-gray-600">Moved in {formatDate(occupancy.move_in_date)}</p>
                <p className="text-sm text-gray-600">Moved out {occupancy.move_out_date ? formatDate(occupancy.move_out_date) : 'Current tenant'}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-gray-900">Monthly rent history</h3>
          <div className="mt-4 space-y-3">
            {rents.map((rent) => (
              <div key={rent.id} className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                <div className="flex items-center justify-between">
                  <p className="font-semibold text-gray-900">{rent.year}-{rent.month.toString().padStart(2, '0')}</p>
                  <span className="rounded-full bg-slate-100 px-3 py-1 text-sm font-medium text-slate-700">{rent.status}</span>
                </div>
                <p className="mt-2 text-sm text-gray-600">Due {rent.due_date ? formatDate(rent.due_date) : '—'}</p>
                <p className="text-sm text-gray-600">Paid {formatCurrency(rent.amount_paid)} of {formatCurrency(rent.amount_due)}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
