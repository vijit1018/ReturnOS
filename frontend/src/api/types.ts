export type UserRole = "admin" | "reviewer";

export type User = {
  id: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
};

export type TokenResponse = {
  access_token: string;
  token_type: string;
  user: User;
};

export type OrderItem = {
  id: string;
  sku: string;
  product_name: string;
  quantity: number;
  unit_price: number;
  metadata: Record<string, unknown>;
};

export type Order = {
  id: string;
  external_order_id: string;
  customer_name: string;
  customer_email: string;
  currency: string;
  total_amount: number;
  status: string;
  metadata: Record<string, unknown>;
  created_at: string;
  items: OrderItem[];
};

export type ReturnItem = {
  id: string;
  order_item_id: string;
  quantity_requested: number;
  quantity_approved: number;
  condition_status: string;
  refund_status: string;
  refund_amount: number;
  inspection_notes: string | null;
};

export type ReturnRequest = {
  id: string;
  order_id: string;
  requested_by: string;
  reason_summary: string;
  status: string;
  risk_decision: string | null;
  created_at: string;
  updated_at: string;
  items: ReturnItem[];
};

export type RiskSignal = {
  signal_type: string;
  signal_value: Record<string, unknown>;
  weight: number;
  explanation: string;
};

export type RiskAssessment = {
  id: string;
  return_request_id: string;
  score: number;
  decision: string;
  ruleset_version: string;
  created_at: string;
  signals: RiskSignal[];
};

export type RefundLineItem = {
  id: string;
  return_item_id: string;
  approved_amount: number;
  reason: string;
};

export type Refund = {
  id: string;
  return_request_id: string;
  idempotency_key: string;
  status: string;
  total_amount: number;
  provider_ref: string | null;
  created_at: string;
  updated_at: string;
  line_items: RefundLineItem[];
};

export type AuditEvent = {
  id: string;
  actor_id: string | null;
  entity_type: string;
  entity_id: string;
  action: string;
  metadata: Record<string, unknown>;
  created_at: string;
};
