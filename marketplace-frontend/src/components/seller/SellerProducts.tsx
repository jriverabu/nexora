"use client";

import { useState, type FormEvent } from "react";
import { ErrorAlert } from "@/components/ErrorAlert";
import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Spinner } from "@/components/ui/Spinner";
import { addMyParameter, listMyProducts, publishProduct } from "@/lib/api/seller";
import { useResource } from "@/lib/useResource";

/** A seller publishes a product and its relative measures. An admin reviews it before customers see it. */
export function SellerProducts() {
  const [reload, setReload] = useState(0);
  const products = useResource(`seller:products:${reload}`, (signal) => listMyProducts(signal));
  const [form, setForm] = useState({
    code: "",
    name: "",
    description: "",
    category: "",
    template: "",
    version: "1",
  });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [created, setCreated] = useState<string | null>(null);

  const [target, setTarget] = useState("");
  const [measure, setMeasure] = useState({ name: "", label: "", def: "", min: "", max: "" });
  const [measureError, setMeasureError] = useState<unknown>(null);
  const [measureSaved, setMeasureSaved] = useState(false);

  async function onPublish(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    setCreated(null);
    try {
      const product = await publishProduct({
        code: form.code.trim(),
        name: form.name.trim(),
        description: form.description.trim() || null,
        category: form.category.trim() || null,
        inventor_template_id: form.template.trim(),
        inventor_template_version: form.version.trim(),
        product_type: "SELLABLE",
        is_active: false,
      });
      setCreated(product.name);
      setTarget(product.id);
      setReload((n) => n + 1);
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  async function onAddMeasure(event: FormEvent) {
    event.preventDefault();
    setMeasureError(null);
    setMeasureSaved(false);
    try {
      await addMyParameter(target, {
        name: measure.name.trim(),
        display_name: measure.label.trim(),
        data_type: "NUMBER",
        default_value: measure.def.trim(),
        min_value: measure.min.trim(),
        max_value: measure.max.trim(),
        is_required: true,
        display_order: 0,
      });
      setMeasureSaved(true);
      setMeasure({ name: "", label: "", def: "", min: "", max: "" });
    } catch (err) {
      setMeasureError(err);
    }
  }

  return (
    <div className="stack">
      <h1>Mis productos</h1>
      <Card title="Publicar un producto">
        <form onSubmit={onPublish} className="form-grid" noValidate>
          <Input
            label="Código"
            value={form.code}
            onChange={(e) => setForm({ ...form, code: e.target.value })}
            required
          />
          <Input
            label="Nombre"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            required
          />
          <Input
            label="Descripción"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
          <Input
            label="Categoría"
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
          />
          <Input
            label="Plantilla del modelo 3D"
            value={form.template}
            onChange={(e) => setForm({ ...form, template: e.target.value })}
            required
          />
          <Input
            label="Versión de la plantilla"
            value={form.version}
            onChange={(e) => setForm({ ...form, version: e.target.value })}
            required
          />
          <div className="row-actions">
            <Button type="submit" loading={busy}>
              Publicar
            </Button>
          </div>
        </form>
        {created ? (
          <Alert variant="success">
            «{created}» quedó pendiente de revisión: un administrador debe activarlo antes de que
            los clientes lo vean.
          </Alert>
        ) : null}
        {error ? <ErrorAlert error={error} /> : null}
      </Card>

      {products.status === "ready" && products.data.length > 0 ? (
        <Card title="Medidas relativas del producto">
          <form onSubmit={onAddMeasure} className="form-grid" noValidate>
            <label>
              Producto
              <select value={target} onChange={(e) => setTarget(e.target.value)} required>
                <option value="">Elige un producto</option>
                {products.data
                  .filter((p) => !p.is_active)
                  .map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name}
                    </option>
                  ))}
              </select>
            </label>
            <Input
              label="Clave de la medida"
              value={measure.name}
              onChange={(e) => setMeasure({ ...measure, name: e.target.value })}
              required
            />
            <Input
              label="Nombre visible (con unidad)"
              value={measure.label}
              onChange={(e) => setMeasure({ ...measure, label: e.target.value })}
              required
            />
            <Input
              label="Valor por defecto"
              value={measure.def}
              onChange={(e) => setMeasure({ ...measure, def: e.target.value })}
              required
            />
            <Input
              label="Mínimo"
              value={measure.min}
              onChange={(e) => setMeasure({ ...measure, min: e.target.value })}
              required
            />
            <Input
              label="Máximo"
              value={measure.max}
              onChange={(e) => setMeasure({ ...measure, max: e.target.value })}
              required
            />
            <div className="row-actions">
              <Button type="submit" disabled={!target}>
                Agregar medida
              </Button>
            </div>
          </form>
          {measureSaved ? <Alert variant="success">Medida agregada.</Alert> : null}
          {measureError ? <ErrorAlert error={measureError} /> : null}
        </Card>
      ) : null}

      {products.status === "loading" ? <Spinner label="Cargando tus productos" /> : null}
      {products.status === "error" ? <ErrorAlert error={products.error} /> : null}
      {products.status === "ready" ? (
        products.data.length === 0 ? (
          <p className="muted">Todavía no has publicado productos.</p>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Código</th>
                  <th>Nombre</th>
                  <th>Estado</th>
                </tr>
              </thead>
              <tbody>
                {products.data.map((p) => (
                  <tr key={p.id}>
                    <td className="mono">{p.code}</td>
                    <td>{p.name}</td>
                    <td>{p.is_active ? "Publicado" : "Pendiente de revisión"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      ) : null}
    </div>
  );
}
