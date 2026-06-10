import { Avatar, Button } from "@openfelt/ui";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../store/auth";

export function TopBar() {
  const user = useAuth((s) => s.user);
  const signOut = useAuth((s) => s.signOut);
  const nav = useNavigate();

  async function onSignOut() {
    await signOut();
    nav("/signin", { replace: true });
  }

  return (
    <header className="topbar">
      <div className="topbar__brand">
        <span className="brand-dot" /> OpenFelt
      </div>
      <div className="spacer" />
      {user ? <Avatar name={user.name} src={user.avatar_url} /> : null}
      <Button variant="ghost" onClick={onSignOut}>
        Sign out
      </Button>
    </header>
  );
}
