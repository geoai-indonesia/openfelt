import { Button, FormField, Panel, TextInput } from "@openfelt/ui";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { api, ApiError, BASE_URL } from "../lib/api";
import { useAuth } from "../store/auth";

export function SignInPage() {
  const nav = useNavigate();
  const status = useAuth((s) => s.status);
  const init = useAuth((s) => s.init);
  const signIn = useAuth((s) => s.signIn);
  const register = useAuth((s) => s.register);

  const [mode, setMode] = useState<"signin" | "register">("signin");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [providers, setProviders] = useState<string[]>([]);

  useEffect(() => {
    if (status === "idle") void init();
  }, [status, init]);
  useEffect(() => {
    if (status === "authed") nav("/dashboard", { replace: true });
  }, [status, nav]);
  useEffect(() => {
    api
      .get<{ providers: string[] }>("/api/auth/providers")
      .then((r) => setProviders(r.providers))
      .catch(() => setProviders([]));
  }, []);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      if (mode === "signin") await signIn(email, password);
      else await register(name, email, password);
      nav("/dashboard", { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-screen">
      <Panel className="auth-card">
        <div className="row" style={{ marginBottom: 8 }}>
          <span className="brand-dot" /> <strong>OpenFelt</strong>
        </div>
        <h1>{mode === "signin" ? "Sign in" : "Create your account"}</h1>
        <p className="subtle" style={{ marginTop: 0, marginBottom: 20 }}>
          Make a map in minutes — no GIS expertise required.
        </p>

        <form className="stack" onSubmit={onSubmit}>
          {mode === "register" ? (
            <FormField label="Name" htmlFor="name">
              <TextInput
                id="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
                autoComplete="name"
              />
            </FormField>
          ) : null}
          <FormField label="Email" htmlFor="email">
            <TextInput
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              autoComplete="email"
            />
          </FormField>
          <FormField
            label="Password"
            htmlFor="password"
            hint={mode === "register" ? "At least 8 characters" : undefined}
          >
            <TextInput
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={8}
              autoComplete={mode === "signin" ? "current-password" : "new-password"}
            />
          </FormField>
          {error ? <span className="error-text">{error}</span> : null}
          <Button type="submit" disabled={busy}>
            {busy ? "Please wait…" : mode === "signin" ? "Sign in" : "Create account"}
          </Button>
        </form>

        {providers.length > 0 ? (
          <div className="stack" style={{ marginTop: 16 }}>
            {providers.map((p) => (
              <Button
                key={p}
                variant="secondary"
                onClick={() => {
                  window.location.href = `${BASE_URL}/api/auth/oauth/${p}/login`;
                }}
              >
                Continue with {p.charAt(0).toUpperCase() + p.slice(1)}
              </Button>
            ))}
          </div>
        ) : null}

        <p className="subtle" style={{ marginTop: 20 }}>
          {mode === "signin" ? "New to OpenFelt? " : "Already have an account? "}
          <a
            href="#"
            onClick={(e) => {
              e.preventDefault();
              setMode(mode === "signin" ? "register" : "signin");
              setError(null);
            }}
          >
            {mode === "signin" ? "Create an account" : "Sign in"}
          </a>
        </p>
      </Panel>
    </div>
  );
}
