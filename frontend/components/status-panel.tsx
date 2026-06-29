type StatusPanelProps = {
  status: string;
};

export function StatusPanel({ status }: StatusPanelProps) {
  return (
    <div className="mt-8 inline-flex items-center gap-2 rounded-md border border-emerald-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm">
      <span className="h-2.5 w-2.5 rounded-full bg-emerald-500" />
      <span>System Status: {status}</span>
    </div>
  );
}
