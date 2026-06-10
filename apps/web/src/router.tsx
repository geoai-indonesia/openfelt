import { createBrowserRouter, Navigate } from "react-router-dom";

import { ProtectedRoute } from "./components/ProtectedRoute";
import { DashboardPage } from "./pages/DashboardPage";
import { MapPage } from "./pages/MapPage";
import { SignInPage } from "./pages/SignInPage";
import { StyleguidePage } from "./pages/StyleguidePage";

export const router = createBrowserRouter([
  { path: "/", element: <Navigate to="/dashboard" replace /> },
  { path: "/signin", element: <SignInPage /> },
  { path: "/styleguide", element: <StyleguidePage /> },
  {
    element: <ProtectedRoute />,
    children: [
      { path: "/dashboard", element: <DashboardPage /> },
      { path: "/maps/:mapId", element: <MapPage /> },
    ],
  },
]);
