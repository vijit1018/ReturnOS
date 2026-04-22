import type { Refund } from "../../api/types";
import { Badge } from "../../components/ui/badge";
import { Card } from "../../components/ui/card";
import { formatCurrency, formatDate } from "../../lib/utils";

export function RefundCard({ refunds }: { refunds: Refund[] }) {
  return (
    <Card>
      <h2 className="text-lg font-semibold text-slate-950">Refund trail</h2>
      <p className="mt-1 text-sm text-slate-500">
        Each refund is linked to an idempotency key and line-item breakdown.
      </p>

      {!refunds.length ? (
        <p className="mt-4 text-sm text-slate-500">No refunds have been triggered yet.</p>
      ) : (
        <div className="mt-5 space-y-4">
          {refunds.map((refund) => (
            <div key={refund.id} className="rounded-2xl border border-slate-200 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-medium text-slate-950">
                    {formatCurrency(refund.total_amount)}
                  </p>
                  <p className="text-xs text-slate-500">{formatDate(refund.created_at)}</p>
                </div>
                <Badge tone={refund.status}>{refund.status}</Badge>
              </div>
              <p className="mt-3 text-xs uppercase tracking-wide text-slate-400">
                Idempotency key
              </p>
              <p className="text-sm text-slate-600">{refund.idempotency_key}</p>
              <div className="mt-4 space-y-2">
                {refund.line_items.map((item) => (
                  <div
                    key={item.id}
                    className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-sm"
                  >
                    <span className="text-slate-600">{item.reason}</span>
                    <span className="font-medium text-slate-950">
                      {formatCurrency(item.approved_amount)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
}
