import { RentStatus } from '@/types';

interface StatusBadgeProps {
  status: RentStatus | 'vacant' | 'overdue';
  label?: string;
}

export default function StatusBadge({ status, label }: StatusBadgeProps) {
  const variants: Record<string, string> = {
    paid: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
    partial: 'bg-amber-50 text-amber-700 ring-amber-200',
    pending: 'bg-rose-50 text-rose-700 ring-rose-200',
    overdue: 'bg-rose-50 text-rose-700 ring-rose-200',
    vacant: 'bg-slate-100 text-slate-700 ring-slate-200',
  };

  const displayLabel = label ?? status;

  return (
    <span className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ring-1 ${variants[status]}`}>
      {displayLabel}
    </span>
  );
}
