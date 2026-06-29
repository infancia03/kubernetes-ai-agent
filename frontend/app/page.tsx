import { StatusPanel } from "@/components/status-panel";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-50">
      <section className="mx-auto flex min-h-screen w-full max-w-5xl flex-col items-center justify-center px-6 py-16 text-center">
        <div className="w-full max-w-2xl">
          <p className="mb-3 text-sm font-semibold uppercase tracking-wide text-sky-700">
            AI Kubernetes Agent
          </p>
          <h1 className="text-4xl font-bold tracking-normal text-slate-950 sm:text-5xl">
            Troubleshoot Kubernetes with AI
          </h1>
          <button
            type="button"
            className="mt-8 rounded-md bg-sky-700 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-sky-800 focus:outline-none focus:ring-2 focus:ring-sky-600 focus:ring-offset-2"
          >
            Investigate Cluster
          </button>
          <StatusPanel status="Ready" />
        </div>
      </section>
    </main>
  );
}
