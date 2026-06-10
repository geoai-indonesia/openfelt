import { Spinner } from "@openfelt/ui";
import { useEffect } from "react";
import { Navigate, Outlet } from "react-router-dom";

import { useAuth } from "../store/auth";

export function ProtectedRoute() {
  const status = useAuth((s) => s.status);
  const init = useAuth((s) => s.init);

  useEffect(() => {
    if (status === "idle") void init();
  }, [status, init]);

  if (status === "idle" || status === "loading") {
    return (
      <div className="center-screen">
        <Spinner label="Loading OpenFelt" />
      </div>
    );
  }
  if (status === "anon") {
    return <Navigate to="/signin" replace />;
  }
  return <Outlet />;
}
