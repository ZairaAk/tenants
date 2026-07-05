import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '@/api';
import StatusBadge from '@/components/common/StatusBadge';
import { MonthlyRent, Room, RentStatus, Tenant } from '@/types';
import { formatCurrency, formatDate, getFloorLabel, normalizeFloor } from '@/utils';

interface DashboardSummary {
  occupiedRooms: number;
  vacantRooms: number;
  remainingDue: number;
  overdueRooms: number;
  dueToday: number;
  dueTomorrow: number;
  reminders: string[];
}

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [rents, setRents] = useState<MonthlyRent[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [roomsResponse, tenantsResponse, rentsResponse, vacantResponse] = await Promise.all([
          apiClient.get<Room[]>('/rooms?active_only=true'),
          apiClient.get<Tenant[]>('/tenants?active_only=true'),
          apiClient.get<MonthlyRent[]>('/monthly-rents'),
          apiClient.get<number[]>('/occupancies/vacant-rooms'),
        ]);

        const roomList = roomsResponse.data;
        const rentList = rentsResponse.data;
        const today = new Date();
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);

        const dueToday = rentList.filter((rent: MonthlyRent) => {
          if (rent.status === 'paid') return false;
          return rent.due_date ? formatDate(rent.due_date) === formatDate(today.toISOString()) : false;
        }).length;

        const dueTomorrow = rentList.filter((rent: MonthlyRent) => {
          if (rent.status === 'paid') return false;
          return rent.due_date ? formatDate(rent.due_date) === formatDate(tomorrow.toISOString()) : false;
        }).length;

        const overdue = rentList.filter((rent: MonthlyRent) => {
          if (rent.status === 'paid') return false;
          return rent.due_date ? new Date(rent.due_date) < today : false;
        });

        const remainingDue = rentList.reduce((total: number, rent: MonthlyRent) => {
          const amountDue = Number(rent.amount_due);
          const amountPaid = Number(rent.amount_paid);
          return total + Math.max(amountDue - amountPaid, 0);
        }, 0);

        const reminders = overdue.slice(0, 4).map((rent: MonthlyRent) => `Overdue rent for ${rent.id}`);

        setRooms(roomList);
        setTenants(tenantsResponse.data);
        setRents(rentList);
        setSummary({
          occupiedRooms: roomList.length - vacantResponse.data.length,
          vacantRooms: vacantResponse.data.length,
          remainingDue,
          overdueRooms: overdue.length,
          dueToday,
          dueTomorrow,
          reminders,
        });
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    loadData();
  }, []);

  const floorOverview = useMemo(() => {
    return ['ground', 'first', 'second', 'unknown'].map((floor) => {
      const floorRooms = rooms.filter((room) => normalizeFloor(room.floor) === floor);
      return {
        floor,
        total: floorRooms.length,
        occupied: floorRooms.filter((room) => room.is_active).length,
        vacant: floorRooms.filter((room) => room.is_active).length,
      };
    });
  }, [rooms]);

  if (loading) {
    return <div className="rounded-2xl border border-gray-200 p-6 text-gray-600">Loading dashboard…</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 rounded-3xl border border-gray-200 bg-white p-6 shadow-sm sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Overview</p>
          <h2 className="text-2xl font-semibold text-gray-900">Guest House Dashboard</h2>
        </div>
        <div className="rounded-full bg-emerald-50 px-4 py-2 text-sm font-medium text-emerald-700">
          {tenants.length} active tenants
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {[
          { title: 'Occupied Rooms', value: summary?.occupiedRooms ?? 0, tone: 'bg-emerald-50 text-emerald-700' },
          { title: 'Vacant Rooms', value: summary?.vacantRooms ?? 0, tone: 'bg-slate-100 text-slate-700' },
          { title: 'Remaining Due', value: formatCurrency(summary?.remainingDue ?? 0), tone: 'bg-amber-50 text-amber-700' },
          { title: 'Overdue Rooms', value: summary?.overdueRooms ?? 0, tone: 'bg-rose-50 text-rose-700' },
        ].map((card) => (
          <div key={card.title} className="rounded-3xl border border-gray-200 bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-500">{card.title}</p>
            <p className={`mt-3 text-2xl font-semibold ${card.tone}`}>{card.value}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.4fr_0.8fr]">
        <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Floor-wise room overview</h3>
            <Link to="/rooms" className="text-sm font-medium text-blue-600">Manage rooms</Link>
          </div>
          <div className="grid gap-3 md:grid-cols-3">
            {floorOverview.map((entry) => (
              <div key={entry.floor} className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                <p className="text-sm font-semibold text-gray-700">{getFloorLabel(entry.floor)}{entry.floor !== 'unknown' ? ' Floor' : ''}</p>
                <p className="mt-2 text-2xl font-semibold text-gray-900">{entry.total}</p>
                <p className="mt-1 text-sm text-gray-600">Occupied {entry.occupied} • Vacant {entry.vacant}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Reminder panel</h3>
            <Link to="/calendar" className="text-sm font-medium text-blue-600">View calendar</Link>
          </div>
          <div className="space-y-3">
            <div className="rounded-2xl bg-amber-50 p-4">
              <p className="text-sm font-semibold text-amber-700">Due today</p>
              <p className="text-2xl font-semibold text-amber-900">{summary?.dueToday ?? 0}</p>
            </div>
            <div className="rounded-2xl bg-slate-50 p-4">
              <p className="text-sm font-semibold text-slate-700">Due tomorrow</p>
              <p className="text-2xl font-semibold text-slate-900">{summary?.dueTomorrow ?? 0}</p>
            </div>
            <div className="rounded-2xl border border-gray-200 p-4">
              <p className="text-sm font-semibold text-gray-700">Upcoming reminders</p>
              <ul className="mt-2 space-y-2 text-sm text-gray-600">
                {summary?.reminders?.length ? summary.reminders.map((item) => <li key={item}>{item}</li>) : <li>No overdue reminders.</li>}
              </ul>
            </div>
          </div>
        </div>
      </div>

      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">Recent rent status</h3>
          <Link to="/monthly-rents" className="text-sm font-medium text-blue-600">Open monthly rent</Link>
        </div>
        <div className="space-y-3">
          {rents.slice(0, 6).map((rent) => (
            <div key={rent.id} className="flex flex-col gap-2 rounded-2xl border border-gray-200 bg-gray-50 p-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="font-semibold text-gray-900">Rent #{rent.id}</p>
                <p className="text-sm text-gray-600">Due {rent.due_date ? formatDate(rent.due_date) : '—'}</p>
              </div>
              <div className="flex items-center gap-3">
                <p className="text-sm text-gray-600">{formatCurrency(rent.amount_due)}</p>
                <StatusBadge status={rent.status as RentStatus} label={rent.status} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
