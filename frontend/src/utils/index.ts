import type { Floor } from '@/types';

export function cn(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(' ');
}

export function normalizeFloor(value: string | null | undefined): Floor {
  const normalized = value?.toString().trim().toLowerCase() ?? '';

  switch (normalized) {
    case 'ground':
    case 'g':
    case 'gf':
    case 'ground floor':
    case 'ground-floor':
      return 'ground';
    case 'first':
    case '1':
    case '1st':
    case 'first floor':
    case 'first-floor':
      return 'first';
    case 'second':
    case '2':
    case '2nd':
    case 'second floor':
    case 'second-floor':
      return 'second';
    default:
      return 'unknown';
  }
}

export function getFloorLabel(value: string | null | undefined): string {
  switch (normalizeFloor(value)) {
    case 'ground':
      return 'Ground';
    case 'first':
      return 'First';
    case 'second':
      return 'Second';
    default:
      return 'Unknown Floor';
  }
}

export function formatCurrency(amount: string | number): string {
  const value = typeof amount === 'string' ? parseFloat(amount) : amount;
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatDate(value: string | Date): string {
  const date = typeof value === 'string' ? new Date(value) : value;
  return date.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}
