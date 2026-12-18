"use client";

import { ErrorAlert } from "@/components/ErrorAlert";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { getManufacturingReport } from "@/lib/api/admin";
import type { ManufacturingReport } from "@/lib/api/types";
import { formatMoney } from "@/lib/money";
import { useResource } from "@/lib/useResource";

/** Only http(s) links are rendered as links; anything else is shown as plain text. */
function safeHref(url: string | null): string | null {
  return url && /^https?:\/\//i.test(url) ? url : null;
}

export function ManufacturingReportView({ report }: { report: ManufacturingReport }) {
  return (
    <div className="stack-sm">
      <h3>Matriz de costos de materia prima</h3>
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Material</th>
              <th>Cantidad</th>
              <th>Precio unitario</th>
              <th>Subtotal</th>
              <th>Proveedor</th>
              <th>Teléfono</th>
              <th>Enlace</th>
            </tr>
          </thead>
          <tbody>
            {report.materials.map((line) => {
              const href = safeHref(line.supplier_url);
              return (
                <tr key={line.material_code}>
                  <td>{line.material_name}</td>
                  <td className="num">
                    {line.required_quantity} {line.unit}
                  </td>
                  <td className="num">{line.unit_price}</td>
                  <td className="num">{line.subtotal}</td>
                  <td>{line.supplier_name ?? "—"}</td>
                  <td>{line.supplier_phone ?? "—"}</td>
                  <td>
                    {href ? (
                      <a href={href} target="_blank" rel="noopener noreferrer">
                        Ver proveedor
                      </a>
                    ) : (
                      "—"
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
          <tfoot>
            <tr>
              <th colSpan={3}>Total materiales</th>
              <td className="num">{report.materials_total}</td>
              <td colSpan={3} />
            </tr>
          </tfoot>
        </table>
      </div>

      <h3>Hoja de tiempos del proceso</h3>
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Operación</th>
              <th>Etapa</th>
              <th>Duración (días hábiles)</th>
              <th>Inicio</th>
              <th>Fin</th>
              <th>Ruta crítica</th>
            </tr>
          </thead>
          <tbody>
            {report.time_sheet.map((row, index) => (
              <tr key={`${row.operation}-${index}`}>
                <td>{row.operation}</td>
                <td>{row.stage}</td>
                <td className="num">{row.duration_days ?? "—"}</td>
                <td className="num">{row.start_day ?? "—"}</td>
                <td className="num">{row.end_day ?? "—"}</td>
                <td>{row.on_critical_path ? "Sí" : "No"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        Plazo total: <span className="num">{report.total_days ?? "—"}</span> días hábiles. Entrega
        estimada: <span className="num">{report.delivery_date ?? "—"}</span>
      </p>

      <h3>Precio de venta final</h3>
      <ul>
        {report.price_breakdown.map((line) => (
          <li key={line.label}>
            {line.label}: <span className="num">{line.amount}</span> {report.currency}
          </li>
        ))}
      </ul>
      <p>
        <strong>
          Precio final:{" "}
          {report.total_price
            ? formatMoney(report.total_price.amount, report.total_price.currency)
            : "—"}
        </strong>
      </p>
    </div>
  );
}

export function ManufacturingReportPanel({ quotationId }: { quotationId: string }) {
  const report = useResource(`admin:manufacturing-report:${quotationId}`, (signal) =>
    getManufacturingReport(quotationId, signal),
  );
  return (
    <Card title="Informe de manufactura y costos">
      {report.status === "loading" ? <Spinner label="Cargando informe…" /> : null}
      {report.status === "error" ? <ErrorAlert error={report.error} /> : null}
      {report.status === "ready" ? <ManufacturingReportView report={report.data} /> : null}
    </Card>
  );
}
