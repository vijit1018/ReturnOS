import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, History, PackageSearch } from "lucide-react";
import { Link, useParams } from "react-router-dom";

import { apiRequest } from "../../api/client";
import type { AuditEvent } from "../../api/types";
import { Badge } from "../../components/ui/badge";
import { Card } from "../../components/ui/card";
import { formatCurrency, formatDate } from "../../lib/utils";
import { fetchReturnRefunds } from "../refunds/api";
import { RefundCard } from "../refunds/refund-card";
import { fetchRiskAssessment } from "../risk/api";
import { RiskCard } from "../risk/risk-card";
import { useAuthStore } from "../auth/store";
import { useReturnDetail } from "./hooks";

export function ReturnDetailPage() {
  const { returnId = "" } = useParams();
  const { token } = useAuthStore();
  const returnQuery = useReturnDetail(token, returnId);

  const riskQuery = useQuery({
    queryKey: ["risk", returnId],
    queryFn: () => fetchRiskAssessment(token!, returnId),
    enabled: Boolean(token && returnId),
    retry: false,
  });

  const refundsQuery = useQuery({
    queryKey: ["refunds", returnId],
    queryFn: () => fetchReturnRefunds(token!, returnId),
    enabled: Boolean(token && returnId),
  });

  const eventsQuery = useQuery({
    queryKey: ["events", returnId],
    queryFn: () => apiRequest<AuditEvent[]>(`/returns/${returnId}/events`, { token: token! }),
    enabled: Boolean(token && returnId),
  });

  if (returnQuery.isLoading) {
    return <main className="min-h-screen bg-slate-50 p-8 text-slate-500">Loading return...</main>;
  }

  if (returnQuery.error || !returnQuery.data) {
    return (
      <main className="min-h-screen bg-slate-50 p-8 text-rose-600">
        {returnQuery.error instanceof Error ? returnQuery.error.message : "Return not found"}
      </main>
    );
  }

  const returnRequest = returnQuery.data;

  return (
    <main className="min-h-screen bg-slate-50">
      <div className="mx-auto max-w-7xl px-4 py-8">
        <Link className="mb-4 inline-flex items-center gap-2 text-sm text-slate-600 hover:text-slate-950" to="/">
          <ArrowLeft className="h-4 w-4" />
          Back to inbox
        </Link>

        <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="space-y-6">
            <Card>
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <p className="text-sm uppercase tracking-wide text-slate-400">Return request</p>
                  <h1 className="mt-2 text-3xl font-semibold text-slate-950">
                    {returnRequest.id.slice(0, 8)}
                  </h1>
                  <p className="mt-3 text-sm text-slate-600">{returnRequest.reason_summary}</p>
                </div>
                <div className="flex gap-2">
                  <Badge tone={returnRequest.status}>{returnRequest.status.replaceAll("_", " ")}</Badge>
                  <Badge tone={returnRequest.risk_decision ?? "pending"}>
                    {(returnRequest.risk_decision ?? "pending").replaceAll("_", " ")}
                  </Badge>
                </div>
              </div>
              <div className="mt-6 grid gap-4 md:grid-cols-3">
                <div className="rounded-2xl bg-slate-50 p-4">
                  <p className="text-xs uppercase tracking-wide text-slate-400">Requester</p>
                  <p className="mt-2 text-sm font-medium text-slate-950">{returnRequest.requested_by}</p>
                </div>
                <div className="rounded-2xl bg-slate-50 p-4">
                  <p className="text-xs uppercase tracking-wide text-slate-400">Created</p>
                  <p className="mt-2 text-sm font-medium text-slate-950">{formatDate(returnRequest.created_at)}</p>
                </div>
                <div className="rounded-2xl bg-slate-50 p-4">
                  <p className="text-xs uppercase tracking-wide text-slate-400">Updated</p>
                  <p className="mt-2 text-sm font-medium text-slate-950">{formatDate(returnRequest.updated_at)}</p>
                </div>
              </div>
            </Card>

            <Card>
              <div className="flex items-center gap-3">
                <PackageSearch className="h-10 w-10 rounded-2xl bg-slate-100 p-2 text-slate-700" />
                <div>
                  <h2 className="text-lg font-semibold text-slate-950">Item review</h2>
                  <p className="text-sm text-slate-500">
                    Partial approvals and refund eligibility are tracked at line-item level.
                  </p>
                </div>
              </div>

              <div className="mt-5 overflow-hidden rounded-2xl border border-slate-200">
                <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
                  <thead className="bg-slate-50 text-slate-500">
                    <tr>
                      <th className="px-4 py-3 font-medium">Item</th>
                      <th className="px-4 py-3 font-medium">Qty</th>
                      <th className="px-4 py-3 font-medium">Condition</th>
                      <th className="px-4 py-3 font-medium">Refund</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 bg-white">
                    {returnRequest.items.map((item) => (
                      <tr key={item.id}>
                        <td className="px-4 py-4 text-slate-700">{item.order_item_id.slice(0, 8)}</td>
                        <td className="px-4 py-4 text-slate-700">
                          {item.quantity_approved}/{item.quantity_requested}
                        </td>
                        <td className="px-4 py-4">
                          <Badge tone={item.condition_status}>{item.condition_status.replaceAll("_", " ")}</Badge>
                        </td>
                        <td className="px-4 py-4">
                          <div className="space-y-1">
                            <Badge tone={item.refund_status}>{item.refund_status.replaceAll("_", " ")}</Badge>
                            <p className="text-sm font-medium text-slate-950">
                              {formatCurrency(item.refund_amount)}
                            </p>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>

            <Card>
              <div className="flex items-center gap-3">
                <History className="h-10 w-10 rounded-2xl bg-slate-100 p-2 text-slate-700" />
                <div>
                  <h2 className="text-lg font-semibold text-slate-950">Audit timeline</h2>
                  <p className="text-sm text-slate-500">
                    Every major state change is recorded for replayable operational context.
                  </p>
                </div>
              </div>

              <div className="mt-5 space-y-3">
                {eventsQuery.data?.map((event) => (
                  <div key={event.id} className="rounded-2xl border border-slate-200 p-4">
                    <div className="flex items-center justify-between gap-4">
                      <div>
                        <p className="text-sm font-medium text-slate-950">{event.action.replaceAll("_", " ")}</p>
                        <p className="text-xs text-slate-500">{formatDate(event.created_at)}</p>
                      </div>
                      <Badge tone="pending">{event.entity_type.replaceAll("_", " ")}</Badge>
                    </div>
                  </div>
                ))}
                {!eventsQuery.data?.length ? (
                  <p className="text-sm text-slate-500">No audit events have been recorded yet.</p>
                ) : null}
              </div>
            </Card>
          </div>

          <div className="space-y-6">
            <RiskCard assessment={riskQuery.data ?? null} />
            <RefundCard refunds={refundsQuery.data ?? []} />
          </div>
        </div>
      </div>
    </main>
  );
}
