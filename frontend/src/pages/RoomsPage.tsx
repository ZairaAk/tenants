import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiClient } from '@/api';
import { Floor, Room, RoomType } from '@/types';
import { formatCurrency, getFloorLabel, normalizeFloor } from '@/utils';

interface RoomFormState {
  room_number: string;
  floor: Floor;
  room_type: RoomType;
  monthly_rent: string;
  notes: string;
}

const emptyForm: RoomFormState = {
  room_number: '',
  floor: 'ground',
  room_type: 'single',
  monthly_rent: '',
  notes: '',
};

export default function RoomsPage() {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [vacantRoomIds, setVacantRoomIds] = useState<number[]>([]);
  const [form, setForm] = useState<RoomFormState>(emptyForm);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  async function loadRooms() {
    const [roomsResponse, vacantResponse] = await Promise.all([
      apiClient.get<Room[]>('/rooms?active_only=true'),
      apiClient.get<number[]>('/occupancies/vacant-rooms'),
    ]);
    setRooms(roomsResponse.data);
    setVacantRoomIds(vacantResponse.data);
  }

  useEffect(() => {
    void loadRooms();
  }, []);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    try {
      if (editingId) {
        await apiClient.patch(`/rooms/${editingId}`, {
          ...form,
          monthly_rent: Number(form.monthly_rent),
        });
      } else {
        await apiClient.post('/rooms', {
          ...form,
          monthly_rent: Number(form.monthly_rent),
        });
      }
      setForm(emptyForm);
      setEditingId(null);
      setMessage(editingId ? 'Room updated.' : 'Room added.');
      await loadRooms();
    } catch (error) {
      console.error(error);
      setMessage('Unable to save room.');
    }
  }

  async function handleVacate(roomId: number) {
    try {
      await apiClient.patch(`/rooms/${roomId}/vacate`);
      setMessage('Room marked vacant.');
      await loadRooms();
    } catch (error) {
      console.error(error);
      setMessage('Unable to mark room vacant.');
    }
  }

  const groupedRooms = useMemo(() => {
    return (['ground', 'first', 'second', 'unknown'] as Floor[]).map((floor) => ({
      floor,
      rooms: rooms.filter((room) => normalizeFloor(room.floor) === floor),
    })).filter((group) => group.rooms.length > 0);
  }, [rooms]);

  return (
    <div className="space-y-6">
      <div className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <p className="text-sm font-medium uppercase tracking-[0.2em] text-gray-500">Room management</p>
            <h2 className="text-2xl font-semibold text-gray-900">Rooms</h2>
          </div>
        </div>
        {message ? <div className="mb-4 rounded-2xl bg-emerald-50 p-3 text-sm text-emerald-700">{message}</div> : null}
        <form className="grid gap-4 md:grid-cols-2" onSubmit={handleSubmit}>
          <input className="rounded-2xl border border-gray-200 px-4 py-3" placeholder="Room number" value={form.room_number} onChange={(event) => setForm({ ...form, room_number: event.target.value })} />
          <select className="rounded-2xl border border-gray-200 px-4 py-3" value={form.floor} onChange={(event) => setForm({ ...form, floor: event.target.value as Floor })}>
            <option value="ground">Ground</option>
            <option value="first">First</option>
            <option value="second">Second</option>
            <option value="unknown">Unknown Floor</option>
          </select>
          <select className="rounded-2xl border border-gray-200 px-4 py-3" value={form.room_type} onChange={(event) => setForm({ ...form, room_type: event.target.value as RoomType })}>
            <option value="single">Single</option>
            <option value="2bhk">2 BHK</option>
          </select>
          <input className="rounded-2xl border border-gray-200 px-4 py-3" type="number" placeholder="Monthly rent" value={form.monthly_rent} onChange={(event) => setForm({ ...form, monthly_rent: event.target.value })} />
          <textarea className="rounded-2xl border border-gray-200 px-4 py-3 md:col-span-2" placeholder="Notes" value={form.notes} onChange={(event) => setForm({ ...form, notes: event.target.value })} />
          <div className="md:col-span-2 flex gap-3">
            <button type="submit" className="rounded-2xl bg-gray-900 px-5 py-3 text-sm font-semibold text-white">{editingId ? 'Update room' : 'Add room'}</button>
            {editingId ? <button type="button" className="rounded-2xl border border-gray-300 px-5 py-3 text-sm font-semibold text-gray-700" onClick={() => { setEditingId(null); setForm(emptyForm); }}>Cancel</button> : null}
          </div>
        </form>
      </div>

      <div className="space-y-4">
        {groupedRooms.map((group) => (
          <div key={group.floor} className="rounded-3xl border border-gray-200 bg-white p-6 shadow-sm">
            <h3 className="mb-4 text-lg font-semibold text-gray-900">{getFloorLabel(group.floor)}{group.floor !== 'unknown' ? ' Floor' : ''}</h3>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {group.rooms.map((room) => {
                const isVacant = vacantRoomIds.includes(room.id);
                return (
                  <div key={room.id} className="rounded-2xl border border-gray-200 bg-gray-50 p-4">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <p className="text-sm font-semibold text-gray-900">Room {room.room_number}</p>
                        <p className="text-sm text-gray-600">{room.room_type} • {getFloorLabel(room.floor)}</p>
                      </div>
                      <span className={`rounded-full px-3 py-1 text-xs font-semibold ${isVacant ? 'bg-slate-100 text-slate-700' : 'bg-emerald-50 text-emerald-700'}`}>{isVacant ? 'Vacant' : 'Occupied'}</span>
                    </div>
                    <p className="mt-3 text-sm text-gray-600">Rent {formatCurrency(room.monthly_rent)}</p>
                    <div className="mt-4 flex flex-wrap gap-2">
                      <Link to={`/rooms/${room.id}`} className="rounded-2xl border border-gray-300 px-3 py-2 text-sm font-semibold text-gray-700">Details</Link>
                      <button type="button" className="rounded-2xl border border-gray-300 px-3 py-2 text-sm font-semibold text-gray-700" onClick={() => { setEditingId(room.id); setForm({ room_number: room.room_number, floor: room.floor, room_type: room.room_type, monthly_rent: String(room.monthly_rent), notes: room.notes ?? '' }); }}>Edit</button>
                      <button type="button" className="rounded-2xl border border-gray-300 px-3 py-2 text-sm font-semibold text-gray-700" onClick={() => void handleVacate(room.id)}>Mark vacant</button>
                    </div>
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
