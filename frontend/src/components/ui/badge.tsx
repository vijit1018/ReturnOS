import type { HTMLAttributes } from "react";

import { cn } from "../../lib/utils";

const toneStyles: Record<string, string> = {
  approve: "bg-emerald-100 text-emerald-700",
  approved: "bg-emerald-100 text-emerald-700",
  review: "bg-amber-100 text-amber-800",
  pending: "bg-slate-100 text-slate-700",
  requested: "bg-blue-100 text-blue-700",
  partially_approved: "bg-orange-100 text-orange-700",
  under_review: "bg-violet-100 text-violet-700",
  refunded: "bg-emerald-100 text-emerald-700",
  reconciled: "bg-teal-100 text-teal-700",
};

export function Badge({
  children,
  className,
  tone = "pending",
  ...props
}: HTMLAttributes<HTMLSpanElement> & { tone?: string }) {
  return (
    <span
      className={cn(
        "inline-flex rounded-full px-2.5 py-1 text-xs font-medium capitalize",
        toneStyles[tone] ?? toneStyles.pending,
        className,
      )}
      {...props}
    >
      {children}
    </span>
  );
}
