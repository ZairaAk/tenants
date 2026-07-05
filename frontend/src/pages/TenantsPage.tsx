import { useEffect, useState } from 'react';
import { apiClient } from '@/api';
import { Tenant } from '@/types';
import { formatCurrency } from '@/utils';

interface TenantFormState {
  name: string;
  phone: string;
  email: string;
  id_proof: string;
  notes: string;
}

const emptyForm: TenantFormState = {
  name: '',
  phone: '',
  email: '',
  id_proof: '',
  notes: '',
};

export default function TenantsPage() {
  const [tenants, setTenants] = useState<Tenant[]>([]);
  const [form, setForm] = useState<TenantFormState>(emptyForm);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  async function loadTenants() {
    const response = await apiClient.get<Tenant[]>('/tenants?active_only=true');
    setTenants(response.data);
  }

  useEffect(() => {
    void loadTenants();
  }, []);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    try {
      if (editingId) {
        await apiClient.patch(`/tenants/${editingId}`, form);
      } else {
        await apiClient.post('/tenants', form);
      }
      setForm(emptyForm);
      setEditingId(null);
      setMessage(editingId ? 'Tenant updated.' : 'Tenant added.');
      await loadTenants();
    } catch (error) {
      console.error(error);
      setMessage('Unable to save tenant.');
    }
  }

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-4">
          <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Tenant management</p>
          <h2 className="text-2xl font-semibold text-gray-900">Tenants</h2>
        </div>
        {message ? <div className="mb-4 rounded-2xl bg-emerald-50 p-3 text-sm text-emerald-700">{message}</div> : null}
        <form className="grid gap-4 md:grid-cols-2" onSubmit={handleSubmit}>
          <input className="rounded-2xl border border-gray-200 px-4 py-3" placeholder="Name" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
          <input className="rounded-2xl border border-gray-200 px-4 py-3" placeholder="Phone" value={form.phone} onChange={(event) => setForm({ ...form, phone: event.target.value })} />
          <input className="rounded-2xl border border-gray-200 px-4 py-3" placeholder="Email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} />
          <input className="rounded-2xl border border-gray-200 px-4 py-3" placeholder="ID proof" value={form.id_proof} onChange={(event) => setForm({ ...form, id_proof: event.target.value })} />
          <textarea className="rounded-2xl border border-gray-200 px-4 py-3 md:col-span-2" placeholder="Notes" value={form.notes} onChange={(event) => setForm({ ...form, notes: event.target.value })} />
          <div className="md:col-span-2 flex gap-3">
            <button type="submit" className="rounded-2xl bg-gray-900 px-5 py-3 text-sm font-semibold text-white">{editingId ? 'Update tenant' : 'Add tenant'}</button>
            {editingId ? <button type="button" className="rounded-2xl border border-gray-300 px-5 py-3 text-sm font-semibold text-gray-700" onClick={() => { setEditingId(null); setForm(emptyForm); }}>Cancel</button> : null}
          </div>
        </form>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {tenants.map((tenant) => (
          <div key={tenant.id} className="rounded-3xl border border-gray-200 bg-white p-5 shadow-sm">
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="text-lg font-semibold text-gray-900">{tenant.name}</p>
                <p className="text-sm text-gray-600">{tenant.phone ?? 'No phone'}</p>
              </div>
              <div className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">{formatCurrency(tenant.advance_balance)}</div>
            </div>
            <p className="mt-3 text-sm text-gray-600">{tenant.notes ?? 'No notes'}</p>
            <div className="mt-4 flex gap-2">
              <button type="button" className="rounded-2xl border border-gray-300 px-3 py-2 text-sm font-semibold text-gray-700" onClick={() => { setEditingId(tenant.id); setForm({ name: tenant.name, phone: tenant.phone ?? '', email: tenant.email ?? '', id_proof: tenant.id_proof ?? '', notes: tenant.notes ?? '' }); }}>Edit</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
