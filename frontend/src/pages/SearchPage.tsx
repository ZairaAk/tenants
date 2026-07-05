import { useEffect, useState } from 'react';
import { apiClient } from '@/api';
import { Tenant } from '@/types';

export default function SearchPage() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Tenant[]>([]);

  useEffect(() => {
    const handler = window.setTimeout(() => {
      if (!query.trim()) {
        setResults([]);
        return;
      }
      void apiClient.get<Tenant[]>(`/tenants?search=${encodeURIComponent(query)}`).then((response: { data: Tenant[] }) => setResults(response.data));
    }, 250);

    return () => window.clearTimeout(handler);
  }, [query]);

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Search</p>
        <h2 className="text-2xl font-semibold text-gray-900">Find tenants</h2>
        <input className="mt-4 w-full rounded-2xl border border-gray-200 px-4 py-3" placeholder="Search by tenant name or phone" value={query} onChange={(event) => setQuery(event.target.value)} />
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        {results.map((tenant) => (
          <div key={tenant.id} className="rounded-3xl border border-gray-200 bg-white p-5 shadow-sm">
            <p className="text-lg font-semibold text-gray-900">{tenant.name}</p>
            <p className="text-sm text-gray-600">{tenant.phone ?? 'No phone'}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
