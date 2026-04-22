import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { Button } from "../../components/ui/button";
import { Card } from "../../components/ui/card";
import { loginUser, registerUser } from "./api";
import { useAuthStore } from "./store";

export function LoginPage() {
  const navigate = useNavigate();
  const { setSession } = useAuthStore();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("admin@returnos.dev");
  const [password, setPassword] = useState("changeme123");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setLoading(true);

    try {
      if (mode === "register") {
        await registerUser({ email, password, role: "admin" });
      }
      const session = await loginUser({ email, password });
      setSession(session);
      navigate("/");
    } catch (submissionError) {
      setError(submissionError instanceof Error ? submissionError.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-12">
      <div className="mx-auto grid max-w-6xl gap-8 lg:grid-cols-[1.2fr_0.8fr]">
        <section className="rounded-3xl bg-slate-950 p-10 text-white">
          <p className="text-sm uppercase tracking-[0.2em] text-slate-300">ReturnOS</p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight">
            Fraud-aware reverse logistics for modern commerce teams.
          </h1>
          <p className="mt-4 max-w-2xl text-base text-slate-300">
            Review returns at the item level, explain risk decisions, and trigger refund-safe
            workflows without losing auditability.
          </p>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {[
              "Item-level approval and inspection",
              "Explainable fraud scoring",
              "Idempotent partial refunds",
            ].map((feature) => (
              <div key={feature} className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 text-sm">
                {feature}
              </div>
            ))}
          </div>
        </section>

        <Card className="self-start">
          <h2 className="text-2xl font-semibold text-slate-950">
            {mode === "login" ? "Sign in" : "Create admin account"}
          </h2>
          <p className="mt-2 text-sm text-slate-600">
            Use the seeded demo values or create your own admin account.
          </p>
          <form className="mt-6 space-y-4" onSubmit={handleSubmit}>
            <label className="block text-sm font-medium text-slate-700">
              Email
              <input
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 outline-none ring-0 focus:border-slate-400"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
              />
            </label>
            <label className="block text-sm font-medium text-slate-700">
              Password
              <input
                className="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 outline-none ring-0 focus:border-slate-400"
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
              />
            </label>
            {error ? <p className="text-sm text-rose-600">{error}</p> : null}
            <Button className="w-full" disabled={loading} type="submit">
              {loading ? "Please wait..." : mode === "login" ? "Sign in" : "Register and sign in"}
            </Button>
          </form>
          <button
            className="mt-4 text-sm text-slate-600 underline"
            onClick={() => setMode(mode === "login" ? "register" : "login")}
            type="button"
          >
            {mode === "login"
              ? "Need a local admin account? Register here."
              : "Already registered? Go back to sign in."}
          </button>
        </Card>
      </div>
    </main>
  );
}
