import { useEffect, useMemo, useState } from 'react';
import { apiClient } from '@/api';
import { MonthlyRent } from '@/types';

export default function CalendarPage() {
  const [rents, setRents] = useState<MonthlyRent[]>([]);

  useEffect(() => {
    void apiClient.get<MonthlyRent[]>('/monthly-rents').then((response: { data: MonthlyRent[] }) => setRents(response.data));
  }, []);

  const byMonth = useMemo(() => {
    return rents.reduce<Record<string, MonthlyRent[]>>((acc, rent) => {
      const key = `${rent.year}-${rent.month.toString().padStart(2, '0')}`;
      acc[key] = acc[key] ?? [];
      acc[key].push(rent);
      return acc;
    }, {});
  }, [rents]);

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Calendar</p>
        <h2 className="text-2xl font-semibold text-gray-900">Rent due calendar</h2>
      </div>
      <div className="space-y-4">
        {Object.entries(byMonth).map(([monthKey, monthRents]) => (
          <div key={monthKey} className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
            <h3 className="text-lg font-semibold text-gray-900">{monthKey}</h3>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              {monthRents.map((rent) => {
                const overdue = rent.status !== 'paid' && rent.due_date ? new Date(rent.due_date) < new Date() : false;
                return (
                  <div key={rent.id} className={`rounded-2xl border p-4 ${overdue ? 'border-rose-200 bg-rose-50' : 'border-gray-200 bg-gray-50'}`}>
                    <p className="font-semibold text-gray-900">Rent #{rent.id}</p>
                    <p className="text-sm text-gray-600">Due {rent.due_date ?? '—'}</p>
                    <p className="mt-1 text-sm font-medium text-gray-700">Status: {rent.status}</p>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
