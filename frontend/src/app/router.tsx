import type { ReactElement } from "react";
import { createBrowserRouter, Navigate } from "react-router-dom";

import App from "../App";
import { LoginPage } from "../features/auth/login-page";
import { useAuthStore } from "../features/auth/store";
import { ReturnDetailPage } from "../features/returns/return-detail-page";
import { ReturnsListPage } from "../features/returns/returns-list-page";

function ProtectedRoute({ children }: { children: ReactElement }) {
  const token = useAuthStore((state) => state.token);
  if (!token) {
    return <Navigate replace to="/login" />;
  }
  return children;
}

export const router = createBrowserRouter([
  {
    path: "/",
    element: <App />,
    children: [
      {
        index: true,
        element: (
          <ProtectedRoute>
            <ReturnsListPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "returns/:returnId",
        element: (
          <ProtectedRoute>
            <ReturnDetailPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "login",
        element: <LoginPage />,
      },
    ],
  },
]);
