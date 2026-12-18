"use client";

import Link from "next/link";
import type { ReactNode } from "react";
import { Alert } from "@/components/ui/Alert";
import { Spinner } from "@/components/ui/Spinner";
import { useAuth } from "./AuthProvider";

/** Route guard for the seller pages: only SELLER (and ADMIN) accounts see the content. */
export function RequireSeller({ children }: { children: ReactNode }) {
  const { status, user } = useAuth();
  if (status !== "authenticated") {
    return (
      <div className="page-center">
        <Spinner label="Verificando permisos" />
      </div>
    );
  }
  if (user?.role !== "SELLER" && user?.role !== "ADMIN") {
    return (
      <Alert variant="error" title="Acceso denegado">
        <p>Esta página es solo para cuentas de vendedor.</p>
        <p>
          <Link href="/">Volver al catálogo</Link>
        </p>
      </Alert>
    );
  }
  return <>{children}</>;
}
