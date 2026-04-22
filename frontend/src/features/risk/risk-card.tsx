import { ShieldAlert } from "lucide-react";

import type { RiskAssessment } from "../../api/types";
import { Badge } from "../../components/ui/badge";
import { Card } from "../../components/ui/card";

export function RiskCard({ assessment }: { assessment: RiskAssessment | null }) {
  return (
    <Card>
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-lg font-semibold text-slate-950">Fraud assessment</h2>
          <p className="text-sm text-slate-500">
            ReturnOS explains each weighted signal so reviewers can justify approvals.
          </p>
        </div>
        <ShieldAlert className="h-10 w-10 rounded-2xl bg-amber-100 p-2 text-amber-700" />
      </div>

      {!assessment ? (
        <p className="mt-4 text-sm text-slate-500">No risk assessment has been recorded yet.</p>
      ) : (
        <div className="mt-5 space-y-4">
          <div className="flex items-center gap-3">
            <Badge tone={assessment.decision}>{assessment.decision}</Badge>
            <span className="text-sm text-slate-500">Score {assessment.score.toFixed(2)}</span>
          </div>
          <div className="space-y-3">
            {assessment.signals.map((signal) => (
              <div key={signal.signal_type} className="rounded-2xl border border-slate-200 p-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-medium text-slate-950">
                    {signal.signal_type.replaceAll("_", " ")}
                  </h3>
                  <span className="text-xs font-medium text-slate-500">
                    Weight {signal.weight.toFixed(2)}
                  </span>
                </div>
                <p className="mt-2 text-sm text-slate-600">{signal.explanation}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
}
