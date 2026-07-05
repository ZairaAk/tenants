import { useEffect, useState } from 'react';
import { apiClient } from '@/api';
import { MonthlyRent, Room } from '@/types';
import { formatCurrency } from '@/utils';

export default function ReportsPage() {
  const [rents, setRents] = useState<MonthlyRent[]>([]);
  const [rooms, setRooms] = useState<Room[]>([]);

  useEffect(() => {
    async function loadData() {
      const [rentResponse, roomResponse] = await Promise.all([
        apiClient.get<MonthlyRent[]>('/monthly-rents'),
        apiClient.get<Room[]>('/rooms?active_only=true'),
      ]);
      setRents(rentResponse.data);
      setRooms(roomResponse.data);
    }

    void loadData();
  }, []);

  const collectedRent = rents.reduce((sum, rent) => sum + Number(rent.amount_paid), 0);
  const remainingDue = rents.reduce((sum, rent) => sum + Math.max(Number(rent.amount_due) - Number(rent.amount_paid), 0), 0);
  const paidRooms = rents.filter((rent) => rent.status === 'paid').length;
  const partialRooms = rents.filter((rent) => rent.status === 'partial').length;
  const pendingRooms = rents.filter((rent) => rent.status === 'pending').length;

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Reports</p>
        <h2 className="text-2xl font-semibold text-gray-900">Rent summary</h2>
      </div>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
        {[
          { label: 'Collected Rent', value: formatCurrency(collectedRent) },
          { label: 'Remaining Due', value: formatCurrency(remainingDue) },
          { label: 'Paid Rooms', value: paidRooms },
          { label: 'Partial Rooms', value: partialRooms },
          { label: 'Pending Rooms', value: pendingRooms },
        ].map((item) => (
          <div key={item.label} className="rounded-3xl border border-gray-200 bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-500">{item.label}</p>
            <p className="mt-3 text-2xl font-semibold text-gray-900">{item.value}</p>
          </div>
        ))}
      </div>
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <h3 className="text-lg font-semibold text-gray-900">Room inventory</h3>
        <p className="mt-2 text-sm text-gray-600">{rooms.length} active rooms</p>
      </div>
    </div>
  );
}
