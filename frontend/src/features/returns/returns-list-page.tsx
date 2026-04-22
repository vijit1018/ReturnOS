import { Link } from "react-router-dom";
import { AlertTriangle, PackageCheck, RefreshCcw, ShieldCheck } from "lucide-react";

import { Badge } from "../../components/ui/badge";
import { Card } from "../../components/ui/card";
import { useAuthStore } from "../auth/store";
import { useReturns } from "./hooks";
import { formatDate } from "../../lib/utils";

export function ReturnsListPage() {
  const { token, user, clearSession } = useAuthStore();
  const returnsQuery = useReturns(token);

  const stats = {
    total: returnsQuery.data?.length ?? 0,
    review: returnsQuery.data?.filter((item) => item.risk_decision === "review").length ?? 0,
    refunded: returnsQuery.data?.filter((item) => item.status === "refunded").length ?? 0,
  };

  return (
    <main className="min-h-screen bg-slate-50">
      <div className="mx-auto max-w-7xl px-4 py-8">
        <header className="mb-8 flex flex-col gap-4 rounded-3xl bg-slate-950 p-8 text-white lg:flex-row lg:items-start lg:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.2em] text-slate-300">Operations console</p>
            <h1 className="mt-3 text-3xl font-semibold">ReturnOS Control Room</h1>
            <p className="mt-3 max-w-2xl text-sm text-slate-300">
              Review return requests, track risk posture, and inspect event-safe refund outcomes
              without leaving the dashboard.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <div className="rounded-2xl bg-slate-900 px-4 py-3 text-right">
              <p className="text-xs uppercase tracking-wide text-slate-400">Signed in as</p>
              <p className="text-sm font-medium">{user?.email}</p>
            </div>
            <button
              className="rounded-xl border border-slate-700 px-4 py-2 text-sm text-slate-100 hover:bg-slate-900"
              onClick={clearSession}
              type="button"
            >
              Sign out
            </button>
          </div>
        </header>

        <section className="mb-8 grid gap-4 md:grid-cols-3">
          <Card className="flex items-center gap-4">
            <PackageCheck className="h-10 w-10 rounded-2xl bg-slate-100 p-2 text-slate-700" />
            <div>
              <p className="text-sm text-slate-500">Total return requests</p>
              <p className="text-3xl font-semibold text-slate-950">{stats.total}</p>
            </div>
          </Card>
          <Card className="flex items-center gap-4">
            <ShieldCheck className="h-10 w-10 rounded-2xl bg-amber-100 p-2 text-amber-700" />
            <div>
              <p className="text-sm text-slate-500">Needs fraud review</p>
              <p className="text-3xl font-semibold text-slate-950">{stats.review}</p>
            </div>
          </Card>
          <Card className="flex items-center gap-4">
            <RefreshCcw className="h-10 w-10 rounded-2xl bg-emerald-100 p-2 text-emerald-700" />
            <div>
              <p className="text-sm text-slate-500">Refunded cases</p>
              <p className="text-3xl font-semibold text-slate-950">{stats.refunded}</p>
            </div>
          </Card>
        </section>

        <Card>
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-slate-950">Return inbox</h2>
              <p className="text-sm text-slate-500">
                Each record links to item-level review, risk scoring, and refund history.
              </p>
            </div>
          </div>

          {returnsQuery.isLoading ? (
            <p className="text-sm text-slate-500">Loading return requests...</p>
          ) : null}

          {returnsQuery.error ? (
            <div className="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-4 w-4" />
                <span>{returnsQuery.error instanceof Error ? returnsQuery.error.message : "Unable to load returns."}</span>
              </div>
            </div>
          ) : null}

          {!returnsQuery.isLoading && !returnsQuery.data?.length ? (
            <div className="rounded-2xl border border-dashed border-slate-200 bg-slate-50 p-8 text-sm text-slate-500">
              No return requests yet. Use the backend APIs or seed script to create demo data, then
              return here for review and refund inspection.
            </div>
          ) : null}

          {returnsQuery.data?.length ? (
            <div className="overflow-hidden rounded-2xl border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-4 py-3 font-medium">Return</th>
                    <th className="px-4 py-3 font-medium">Requester</th>
                    <th className="px-4 py-3 font-medium">Status</th>
                    <th className="px-4 py-3 font-medium">Risk</th>
                    <th className="px-4 py-3 font-medium">Updated</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 bg-white">
                  {returnsQuery.data.map((returnRequest) => (
                    <tr key={returnRequest.id} className="hover:bg-slate-50">
                      <td className="px-4 py-4 font-medium text-slate-950">
                        <Link className="hover:underline" to={`/returns/${returnRequest.id}`}>
                          {returnRequest.id.slice(0, 8)}
                        </Link>
                      </td>
                      <td className="px-4 py-4 text-slate-600">{returnRequest.requested_by}</td>
                      <td className="px-4 py-4">
                        <Badge tone={returnRequest.status}>{returnRequest.status.replaceAll("_", " ")}</Badge>
                      </td>
                      <td className="px-4 py-4">
                        <Badge tone={returnRequest.risk_decision ?? "pending"}>
                          {(returnRequest.risk_decision ?? "pending").replaceAll("_", " ")}
                        </Badge>
                      </td>
                      <td className="px-4 py-4 text-slate-500">{formatDate(returnRequest.updated_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : null}
        </Card>
      </div>
    </main>
  );
}
