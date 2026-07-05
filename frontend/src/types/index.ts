export type Floor = 'ground' | 'first' | 'second' | 'unknown';
export type RoomType = '2bhk' | 'single';
export type RentStatus = 'pending' | 'partial' | 'paid';
export type PaymentType = 'rent' | 'advance';

export interface PaginatedParams {
  skip?: number;
  limit?: number;
}

export interface Room {
  id: number;
  room_number: string;
  floor: Floor;
  room_type: RoomType;
  monthly_rent: string;
  is_active: boolean;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface Tenant {
  id: number;
  name: string;
  phone: string | null;
  email: string | null;
  id_proof: string | null;
  notes: string | null;
  advance_balance: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Occupancy {
  id: number;
  tenant_id: number;
  room_id: number;
  move_in_date: string;
  move_out_date: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface MonthlyRent {
  id: number;
  tenant_id: number;
  room_id: number;
  year: number;
  month: number;
  amount_due: string;
  amount_paid: string;
  status: RentStatus;
  due_date: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface Payment {
  id: number;
  tenant_id: number;
  monthly_rent_id: number | null;
  payment_type: PaymentType;
  amount: string;
  payment_date: string;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface Admin {
  id: number;
  username: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}
