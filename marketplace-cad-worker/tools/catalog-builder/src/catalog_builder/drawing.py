"""Technical drawing pages of the catalogue PDF (plano técnico), drawn as vector PDF over exact renders.

Sheet 1, the general drawing (A4 landscape):

* three orthographic views (front, top, view from the left) in the first-angle method (ISO 128, NTC 1777),
  rendered with a parallel camera whose pixels map exactly to millimetres, placed at one standard scale;
* overall dimension lines (length X, depth Y, height Z) drawn as vectors on top of the views;
* a small isometric view (not to scale), the selected configuration and a title block.

Following sheets: the parts list, one row per kind of part (identical parts are counted, not repeated) with
the code of every part, the sub-assembly, the envelope size X x Y x Z in mm and the colour; then the detail
sheets (despiece), one dimensioned view per kind of part, each at its own standard scale.

Every size comes from the meshes of the 3D model (the same geometry as the 3D view and the GLB). Nothing is
estimated: a dimension is the axis-aligned envelope of the geometry, and the notes say so.
"""

from __future__ import annotations

import math
import os
import re
import zlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
import pikepdf
from pikepdf import Dictionary, Name, Stream
from PIL import Image

from catalog_builder.mechatronics import NOTE as MECHATRONICS_NOTE
from catalog_builder.mesh import Model, Part
from catalog_builder.nesting import KERF_MM, SHEET_LENGTH_MM, SHEET_WIDTH_MM, NestingPlan

PAGE_W, PAGE_H = 842.0, 595.0  # A4 landscape, points
PT_PER_MM = 72.0 / 25.4
BRAND = "Nexora"

# Standard reduction scales (ISO 5455), 1:n.
# Reduction scales preferred by ISO 5455.
STANDARD_SCALES = (1, 2, 5, 10, 20, 50, 100, 200)
# Material and general tolerance (ISO 2768) of each template, shown in the title block.
TITLE_DATA = {
    "drone-frame": ("PETG-CF o placa de fibra de carbono", "ISO 2768-m"),
    "music-box": ("Madera fina; pasador de acero", "ISO 2768-m"),
    "interior-study": ("Tablero MDF y herrajes comerciales", "ISO 2768-c"),
    "exterior-study": ("Madera tratada o acero; herrajes", "ISO 2768-c"),
}

# Frame and zones (points).
FRAME = (20.0, 20.0, PAGE_W - 20.0, PAGE_H - 20.0)
VIEWS_ZONE = (40.0, 168.0, PAGE_W - 40.0, PAGE_H - 34.0)
TITLE_BLOCK = (PAGE_W - 330.0, 24.0, PAGE_W - 24.0, 158.0)
NOTES_ZONE = (20.0, 20.0, PAGE_W - 334.0, 158.0)
DIM_SPACE = 30.0  # room for a dimension line beside a view
VIEW_GAP = 44.0
LABEL_SPACE = 16.0

# Helvetica advance widths (Adobe AFM, 1/1000 em) for ASCII 32-126.
_HELVETICA = [
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
    556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
    1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
    667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
    333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
    556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584,
]  # fmt: skip
_ACCENTS = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")


def text_width(text: str, size: float, bold: bool = False) -> float:
    """Approximate width in points (exact for ASCII; accented letters count as their base letter)."""
    total = 0
    for ch in text.translate(_ACCENTS):
        code = ord(ch)
        total += _HELVETICA[code - 32] if 32 <= code <= 126 else 556
    return total / 1000 * size * (1.06 if bold else 1.0)


def fit_text(text: str, size: float, width: float, bold: bool = False) -> str:
    if text_width(text, size, bold) <= width:
        return text
    while text and text_width(text + "…", size, bold) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def fmt_mm(value: float) -> str:
    """Millimetres for a drawing: one decimal at most, decimal comma, no thousands separator."""
    rounded = round(float(value), 1)
    if rounded == int(rounded):
        return str(int(rounded))
    return f"{rounded:.1f}".replace(".", ",")


def fmt_scale(n: float) -> str:
    return f"1:{fmt_mm(n)}"


# ------------------------------------------------------------------------------------------------- data


@dataclass(frozen=True)
class SheetInfo:
    """Texts of the title block and the configuration box."""

    product_name: str
    template_id: str
    key: str
    configuration: tuple[tuple[str, str], ...]  # (parameter label, option label), in domain order
    version: str = ""
    date: str = ""
    params: tuple[tuple[str, str], ...] = ()  # raw (name, value) of the configuration


def sheet_info(
    group: object, params: Mapping[str, str], key: str, version: str = "", date: str = ""
) -> SheetInfo:
    """Labels from the group (``product_name``, ``parameter_labels``, ``option_labels``); raw values otherwise."""
    parameter_labels: Mapping[str, str] = getattr(group, "parameter_labels", {}) or {}
    option_labels: Mapping[str, Mapping[str, str]] = getattr(group, "option_labels", {}) or {}
    configuration = tuple(
        (parameter_labels.get(name, name), option_labels.get(name, {}).get(value, value))
        for name, value in params.items()
    )
    return SheetInfo(
        product_name=str(getattr(group, "product_name", "") or key),
        template_id=str(getattr(group, "template_id", "")),
        key=key,
        configuration=configuration,
        version=version,
        date=date,
        params=tuple(params.items()),
    )


@dataclass(frozen=True)
class PartRow:
    """One kind of part: parts with the same base name and the same envelope are counted together."""

    label: str
    codes: tuple[str, ...]
    group: str
    size_mm: tuple[float, float, float]  # envelope along X, Y, Z
    rgba: tuple[float, float, float, float]

    @property
    def quantity(self) -> int:
        return len(self.codes)


_TRAILING_INDEX = re.compile(r"(_[A-Za-z]?\d+)+$")


def part_size(part: Part) -> tuple[float, float, float]:
    lo, hi = part.vertices.min(axis=0), part.vertices.max(axis=0)
    x, y, z = (float(v) for v in hi - lo)
    return (round(x, 1), round(y, 1), round(z, 1))


def overall_size(model: Model) -> tuple[float, float, float]:
    return model.size_mm()


def _common_label(labels: Sequence[str]) -> str:
    """Shared words at the start and the end of the labels ("Pata delantera izquierda del escritorio" and
    "Pata trasera derecha del escritorio" give "Pata del escritorio")."""
    if len(labels) == 1:
        return labels[0]
    words = [label.split() for label in labels]
    prefix: list[str] = []
    for column in zip(*words, strict=False):
        if len(set(column)) != 1:
            break
        prefix.append(column[0])
    suffix: list[str] = []
    for column in zip(*(list(reversed(w[len(prefix) :])) for w in words), strict=False):
        if len(set(column)) != 1:
            break
        suffix.insert(0, column[0])
    joined = " ".join(prefix + suffix)
    joined = re.sub(r"\s+\d+$", "", joined).strip()
    return joined or labels[0]


def part_rows(model: Model, labels: Mapping[str, str]) -> list[PartRow]:
    """Parts grouped by base name (trailing index removed), sub-assembly and envelope, in model order."""
    buckets: dict[tuple[str, str, tuple[float, float, float]], list[Part]] = {}
    for part in model.parts:
        stem = _TRAILING_INDEX.sub("", part.name) or part.name
        # Mirrored parts have the same envelope with X and Y swapped only when rotated; keep them apart.
        key = (stem, re.sub(r"_\d+$", "", part.group), part_size(part))
        buckets.setdefault(key, []).append(part)
    rows: list[PartRow] = []
    for (_stem, group, size), parts in buckets.items():
        names = [p.name for p in parts]
        rows.append(
            PartRow(
                label=_common_label([labels.get(n, n) for n in names]),
                codes=tuple(names),
                group=group.replace("_", " "),
                size_mm=size,
                rgba=parts[0].rgba,
            )
        )
    return rows


def choose_scale(model: Model) -> float:
    """Largest standard reduction 1:n whose three views fit the views zone (A4)."""
    lx, ly, lz = (max(v, 1e-3) for v in overall_size(model))
    zone_w = VIEWS_ZONE[2] - VIEWS_ZONE[0] - DIM_SPACE - VIEW_GAP - DIM_SPACE * 0.2
    zone_h = VIEWS_ZONE[3] - VIEWS_ZONE[1] - DIM_SPACE - VIEW_GAP - 2 * LABEL_SPACE
    # Leave about a fifth of the width for the isometric view.
    s_max = min(zone_w * 0.82 / (lx + ly), zone_h / (lz + ly))
    for n in STANDARD_SCALES:
        if PT_PER_MM / n <= s_max:
            return float(n)
    n = float(STANDARD_SCALES[-1])
    while PT_PER_MM / n > s_max:
        n *= 2
    return n


# ------------------------------------------------------------------------------------------- drawing ops


class Canvas:
    """A tiny builder of PDF content-stream operators (points, origin at the bottom left)."""

    def __init__(self) -> None:
        self.ops: list[bytes] = []

    def raw(self, op: bytes) -> None:
        self.ops.append(op)

    def stroke_width(self, w: float) -> None:
        self.raw(b"%.2f w\n" % w)

    def gray(self, stroke: float, fill: float | None = None) -> None:
        self.raw(b"%.3f G\n" % stroke)
        if fill is not None:
            self.raw(b"%.3f g\n" % fill)

    def line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.raw(b"%.2f %.2f m %.2f %.2f l S\n" % (x1, y1, x2, y2))

    def rect(self, x: float, y: float, w: float, h: float, fill: bool = False, stroke: bool = True) -> None:
        op = b"B" if fill and stroke else (b"f" if fill else b"S")
        self.raw(b"%.2f %.2f %.2f %.2f re %s\n" % (x, y, w, h, op))

    def fill_rgb(self, rgb: Sequence[float]) -> None:
        self.raw(b"%.3f %.3f %.3f rg\n" % tuple(float(c) for c in rgb[:3]))

    def text(
        self, x: float, y: float, size: float, s: str, *, bold: bool = False, align: str = "left"
    ) -> None:
        width = text_width(s, size, bold)
        if align == "center":
            x -= width / 2
        elif align == "right":
            x -= width
        font = b"/F2" if bold else b"/F1"
        self.raw(b"0 g BT %s %.1f Tf %.2f %.2f Td %s Tj ET\n" % (font, size, x, y, _pdf_text(s)))

    def text_vertical(self, x: float, y: float, size: float, s: str) -> None:
        """Text rotated 90 degrees counter-clockwise, centred on (x, y)."""
        y -= text_width(s, size) / 2
        self.raw(b"0 g BT /F1 %.1f Tf 0 1 -1 0 %.2f %.2f Tm %s Tj ET\n" % (size, x, y, _pdf_text(s)))

    def image(self, name: str, x: float, y: float, w: float, h: float) -> None:
        self.raw(b"q %.3f 0 0 %.3f %.3f %.3f cm /%s Do Q\n" % (w, h, x, y, name.encode()))

    def arrow(self, x: float, y: float, dx: float, dy: float, length: float = 6.0, half: float = 1.8) -> None:
        """Filled arrow head with its tip at (x, y), pointing along (dx, dy)."""
        n = (dx * dx + dy * dy) ** 0.5 or 1.0
        ux, uy = dx / n, dy / n
        bx, by = x - ux * length, y - uy * length
        px, py = -uy * half, ux * half
        self.raw(
            b"0 g %.2f %.2f m %.2f %.2f l %.2f %.2f l h f\n" % (x, y, bx + px, by + py, bx - px, by - py)
        )

    def dim_horizontal(self, x1: float, x2: float, y_object: float, y_dim: float, label: str) -> None:
        """Dimension of the distance x1..x2, drawn at height y_dim (above or below y_object)."""
        self.gray(0.0)
        self.stroke_width(0.35)
        up = 1.0 if y_dim > y_object else -1.0
        for x in (x1, x2):
            self.line(x, y_object + 2 * up, x, y_dim + 3 * up)
        self.line(x1, y_dim, x2, y_dim)
        self.arrow(x1, y_dim, -1, 0)
        self.arrow(x2, y_dim, 1, 0)
        if abs(x2 - x1) >= text_width(label, 8.5) + 6:
            self.text((x1 + x2) / 2, y_dim + 2.5, 8.5, label, align="center")
        else:  # short dimension: the value goes beside it
            self.text(max(x1, x2) + 8, y_dim - 3, 8.5, label)

    def dim_vertical(self, y1: float, y2: float, x_object: float, x_dim: float, label: str) -> None:
        self.gray(0.0)
        self.stroke_width(0.35)
        side = 1.0 if x_dim > x_object else -1.0
        for y in (y1, y2):
            self.line(x_object + 2 * side, y, x_dim + 3 * side, y)
        self.line(x_dim, y1, x_dim, y2)
        self.arrow(x_dim, y1, 0, -1)
        self.arrow(x_dim, y2, 0, 1)
        if abs(y2 - y1) >= text_width(label, 8.5) + 6:
            self.text_vertical(x_dim - 2.5, (y1 + y2) / 2, 8.5, label)
        else:  # short dimension: the value goes above it
            self.text(x_dim, max(y1, y2) + 8, 8.5, label, align="center")

    def stream(self, pdf: pikepdf.Pdf) -> pikepdf.Object:
        return pdf.make_indirect(Stream(pdf, b"".join(self.ops)))


def _pdf_text(s: str) -> bytes:
    raw = s.encode("cp1252", errors="replace")
    return b"(" + raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)") + b")"


def image_xobject(pdf: pikepdf.Pdf, png: Path) -> tuple[pikepdf.Object, int, int]:
    """Lossless (Flate) RGB image: thin lines stay sharp, white areas compress to almost nothing."""
    with Image.open(png) as img:
        rgb = img.convert("RGB")
        width, height = rgb.size
        data = rgb.tobytes()
    xobj = Stream(pdf, zlib.compress(data, 9))
    xobj.Type = Name.XObject
    xobj.Subtype = Name.Image
    xobj.Width, xobj.Height = width, height
    xobj.ColorSpace = Name.DeviceRGB
    xobj.BitsPerComponent = 8
    xobj.Filter = Name.FlateDecode
    return pdf.make_indirect(xobj), width, height


# ----------------------------------------------------------------------------------------------- pages


@dataclass(frozen=True)
class PlacedView:
    """An orthographic render and the model envelope along its image axes (mm)."""

    title: str
    png: Path
    mm_per_px: float
    image_u: tuple[float, float]
    image_v: tuple[float, float]
    model_u: tuple[float, float]
    model_v: tuple[float, float]


def _frame(c: Canvas) -> None:
    c.gray(0.0)
    c.stroke_width(1.0)
    x0, y0, x1, y1 = FRAME
    c.rect(x0, y0, x1 - x0, y1 - y0)
    c.stroke_width(0.3)
    c.rect(x0 + 4, y0 + 4, x1 - x0 - 8, y1 - y0 - 8)


def _first_angle_symbol(c: Canvas, x: float, y: float, r: float) -> None:
    """First angle projection symbol of ISO 5456-2: a truncated cone and, to its right, its left view."""
    c.gray(0.0)
    c.stroke_width(0.5)
    small, length = r * 0.5, r * 2.2
    corners = ((x, y - small), (x + length, y - r), (x + length, y + r), (x, y + small))
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        c.line(ax, ay, bx, by)
    cx = x + length + r * 1.6
    for radius in (small, r):
        points = [(cx + radius * math.cos(i * math.pi / 12), y + radius * math.sin(i * math.pi / 12)) for i in range(25)]
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            c.line(ax, ay, bx, by)


def _title_block(c: Canvas, info: SheetInfo, scale: str, sheet: int, sheets: int, title: str) -> None:
    x0, y0, x1, y1 = TITLE_BLOCK
    c.gray(0.0, 1.0)
    c.stroke_width(0.8)
    c.rect(x0, y0, x1 - x0, y1 - y0)
    c.fill_rgb((0.07, 0.09, 0.15))
    c.rect(x0, y1 - 24, x1 - x0, 24, fill=True, stroke=False)
    c.raw(b"1 g BT /F2 11.0 Tf %.2f %.2f Td %s Tj ET\n" % (x0 + 8, y1 - 16, _pdf_text(f"{BRAND} · {title}")))
    material, tolerance = TITLE_DATA.get(info.template_id, ("Según lista de piezas", "ISO 2768-c"))
    shown = f"{scale} (impreso en A4)" if scale.startswith("1:") else scale
    rows = [
        ("Producto", info.product_name),
        ("Plantilla / clave", f"{info.template_id} / {info.key}"),
        ("Escala / unidades", f"{shown} / mm"),
        ("Proyección", "Primer diedro (ISO 5456-2)"),
        ("Material", material),
        ("Tolerancia general", tolerance),
        ("Dibujó / Revisó", f"Generado por Nexora / {os.environ.get('DRAWING_REVIEWER') or '________'}"),
        ("Versión / fecha", f"{info.version or '-'} / {info.date or '-'}"),
        ("Hoja", f"{sheet} de {sheets}"),
    ]
    row_h = (y1 - 24 - y0) / len(rows)
    label_w = 96.0
    c.stroke_width(0.3)
    for i, (label, value) in enumerate(rows):
        top = y1 - 24 - i * row_h
        if i:
            c.gray(0.6)
            c.line(x0, top, x1, top)
        c.gray(0.0)
        c.text(x0 + 6, top - row_h + 4.5, 7.5, label)
        c.text(
            x0 + label_w, top - row_h + 4.5, 8.2, fit_text(value, 8.2, x1 - x0 - label_w - 6, True), bold=True
        )
    c.gray(0.6)
    c.line(x0 + label_w - 5, y0, x0 + label_w - 5, y1 - 24)
    _first_angle_symbol(c, x1 - 40.0, y1 - 24 - 3.5 * row_h, row_h * 0.38)


def _notes(c: Canvas, info: SheetInfo, size: tuple[float, float, float], n_parts: int, n_kinds: int) -> None:
    x0, y0, x1, y1 = NOTES_ZONE
    x0, y0, y1 = x0 + 14, y0 + 10, y1 - 4
    c.text(x0, y1 - 12, 9.5, "Configuración seleccionada", bold=True)
    y = y1 - 26
    col_w = (x1 - x0 - 10) / 2
    for i, (label, value) in enumerate(info.configuration):
        cx = x0 + (i % 2) * col_w
        cy = y - (i // 2) * 12
        c.text(cx, cy, 8.0, f"{label}:")
        c.text(
            cx + min(text_width(f"{label}:", 8.0) + 4, 90),
            cy,
            8.0,
            fit_text(value, 8.0, col_w - 96),
            bold=True,
        )
    y -= ((len(info.configuration) + 1) // 2) * 12 + 8
    lx, ly, lz = size
    c.text(
        x0,
        y,
        8.5,
        f"Dimensiones generales: largo {fmt_mm(lx)} x fondo {fmt_mm(ly)} x alto {fmt_mm(lz)} mm",
        bold=True,
    )
    y -= 12
    c.text(
        x0,
        y,
        8.0,
        f"Piezas: {n_parts} en total, {n_kinds} tipos distintos (lista de piezas en la hoja siguiente).",
    )
    y -= 14
    notes = [
        "Notas: las cotas se miden sobre el modelo 3D de esta configuración (envolvente de la geometría).",
        "No medir sobre el papel: usar las cotas. Cada pieza tiene su vista acotada en las hojas de despiece.",
        "Tolerancia de la malla 0,1 mm. El modelo 3D interactivo está en la última hoja (Adobe Acrobat Reader).",
    ]
    for note in notes:
        c.text(x0, y, 7.2, fit_text(note, 7.2, x1 - x0 - 4))
        y -= 9.5


def _place_view(
    c: Canvas,
    resources: dict[str, pikepdf.Object],
    pdf: pikepdf.Pdf,
    name: str,
    view: PlacedView,
    s: float,
    model_left: float,
    model_bottom: float,
) -> tuple[float, float, float, float]:
    """Draw the view so the model envelope's lower-left corner lands on (model_left, model_bottom).
    Return the model envelope rectangle on the page."""
    xobj, _w, _h = image_xobject(pdf, view.png)
    resources[name] = xobj
    img_x = model_left - (view.model_u[0] - view.image_u[0]) * s
    img_y = model_bottom - (view.model_v[0] - view.image_v[0]) * s
    c.image(
        name, img_x, img_y, (view.image_u[1] - view.image_u[0]) * s, (view.image_v[1] - view.image_v[0]) * s
    )
    width = (view.model_u[1] - view.model_u[0]) * s
    height = (view.model_v[1] - view.model_v[0]) * s
    return model_left, model_bottom, model_left + width, model_bottom + height


def general_sheet(
    pdf: pikepdf.Pdf,
    model: Model,
    info: SheetInfo,
    views: Mapping[str, PlacedView],
    iso_png: Path,
    scale_n: float,
    fonts: Dictionary,
    sheets: int,
    n_kinds: int,
) -> pikepdf.Page:
    """Sheet 1: front, top and left views with overall dimensions, isometric view, configuration, title block."""
    s = PT_PER_MM / scale_n
    c = Canvas()
    images: dict[str, pikepdf.Object] = {}
    _frame(c)
    lx, ly, lz = overall_size(model)
    zx0, zy0, zx1, zy1 = VIEWS_ZONE

    front, top, left = views["front"], views["top"], views["left"]
    fw, fh = (front.model_u[1] - front.model_u[0]) * s, (front.model_v[1] - front.model_v[0]) * s
    tw, th = (top.model_u[1] - top.model_u[0]) * s, (top.model_v[1] - top.model_v[0]) * s
    sw = (left.model_u[1] - left.model_u[0]) * s

    # Centre the grid of views vertically in the zone.
    block_h = DIM_SPACE + fh + LABEL_SPACE + VIEW_GAP + th + LABEL_SPACE
    top_y = zy1 - max(0.0, (zy1 - zy0 - block_h) / 2) - DIM_SPACE
    fx = zx0 + DIM_SPACE
    fy = top_y - fh
    f_rect = _place_view(c, images, pdf, "ImF", front, s, fx, fy)
    l_rect = _place_view(c, images, pdf, "ImL", left, s, fx + fw + VIEW_GAP, fy)
    t_rect = _place_view(c, images, pdf, "ImT", top, s, fx, fy - LABEL_SPACE - VIEW_GAP - th)

    # Projection lines are implied by the alignment. Overall dimensions:
    c.dim_horizontal(f_rect[0], f_rect[2], f_rect[3], f_rect[3] + 16, fmt_mm(lx))  # length, above the front
    c.dim_vertical(f_rect[1], f_rect[3], f_rect[0], f_rect[0] - 16, fmt_mm(lz))  # height, left of the front
    c.dim_horizontal(l_rect[0], l_rect[2], l_rect[3], l_rect[3] + 16, fmt_mm(ly))  # depth, above the side
    c.dim_vertical(t_rect[1], t_rect[3], t_rect[0], t_rect[0] - 16, fmt_mm(ly))  # depth, left of the top view
    for rect, view in ((f_rect, front), (l_rect, left), (t_rect, top)):
        c.text(
            (rect[0] + rect[2]) / 2,
            rect[1] - 12,
            8.5,
            f"{view.title.upper()}  ({fmt_scale(scale_n)})",
            bold=True,
            align="center",
        )

    # Isometric view (not to scale) in the largest free area to the right.
    area_a = (l_rect[2] + 30, zy0, zx1, zy1)
    area_b = (fx + max(fw, tw) + VIEW_GAP, zy0, zx1, fy - LABEL_SPACE - 10)
    area = max(area_a, area_b, key=lambda r: max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1]))
    aw, ah = area[2] - area[0], area[3] - area[1] - LABEL_SPACE
    if aw > 90 and ah > 70:
        xobj, iw, ih = image_xobject(pdf, iso_png)
        images["ImI"] = xobj
        k = min(aw / iw, ah / ih)
        w, h = iw * k, ih * k
        ix = area[0] + (aw - w) / 2
        iy = area[1] + LABEL_SPACE + (ah - h) / 2
        c.image("ImI", ix, iy, w, h)
        c.text(ix + w / 2, iy - 10, 8.5, "VISTA ISOMÉTRICA (SIN ESCALA)", bold=True, align="center")
    del sw

    _notes(c, info, (lx, ly, lz), len(model.parts), n_kinds)
    _title_block(c, info, fmt_scale(scale_n), 1, sheets, "Plano general")
    page = pdf.add_blank_page(page_size=(PAGE_W, PAGE_H))
    page.Contents = c.stream(pdf)
    page.Resources = Dictionary(Font=fonts, XObject=Dictionary({f"/{k}": v for k, v in images.items()}))
    return page


PARTS_PER_SHEET = 26


def parts_sheets(rows: Sequence[PartRow]) -> int:
    return max(1, -(-len(rows) // PARTS_PER_SHEET))


def parts_sheet(
    pdf: pikepdf.Pdf,
    info: SheetInfo,
    rows: Sequence[PartRow],
    first_index: int,
    fonts: Dictionary,
    sheet: int,
    sheets: int,
    total_parts: int,
) -> pikepdf.Page:
    """One sheet of the parts list."""
    c = Canvas()
    _frame(c)
    x0, x1 = 34.0, PAGE_W - 34.0
    y = PAGE_H - 50.0
    c.text(x0, y, 14, f"Lista de piezas: {info.product_name}", bold=True)
    c.text(
        x0,
        y - 15,
        8.5,
        "Medidas en mm: envolvente de cada pieza a lo largo de los ejes del plano general "
        "(X largo, Y fondo, Z alto).",
    )
    columns = [  # (title, width, align)
        ("N.º", 26, "right"),
        ("Pieza", 228, "left"),
        ("Cant.", 34, "right"),
        ("Subensamble", 92, "left"),
        ("X", 52, "right"),
        ("Y", 52, "right"),
        ("Z", 52, "right"),
        ("Color", 40, "left"),
        ("Código de las piezas", 0, "left"),
    ]
    widths: list[float] = [float(w) for _t, w, _a in columns]
    widths[-1] = x1 - x0 - sum(widths[:-1])
    lefts = [x0 + sum(widths[:i]) for i in range(len(widths))]
    row_h = 15.5
    y = PAGE_H - 92.0
    c.fill_rgb((0.07, 0.09, 0.15))
    c.rect(x0, y - 4, x1 - x0, row_h, fill=True, stroke=False)
    for (title, _w, align), left, width in zip(columns, lefts, widths, strict=True):
        tx = left + width - 4 if align == "right" else left + 4
        c.raw(
            b"1 g BT /F2 8.2 Tf %.2f %.2f Td %s Tj ET\n"
            % (tx - (text_width(title, 8.2, True) if align == "right" else 0), y + 1.5, _pdf_text(title))
        )
    y -= row_h
    for i, row in enumerate(rows):
        if i % 2:
            c.fill_rgb((0.95, 0.96, 0.97))
            c.rect(x0, y - 4, x1 - x0, row_h, fill=True, stroke=False)
        codes = ", ".join(row.codes) if len(row.codes) <= 3 else f"{row.codes[0]} … {row.codes[-1]}"
        values = [
            str(first_index + i),
            row.label,
            str(row.quantity),
            row.group or "-",
            fmt_mm(row.size_mm[0]),
            fmt_mm(row.size_mm[1]),
            fmt_mm(row.size_mm[2]),
            "",
            codes,
        ]
        for (_t, _w, align), left, width, value in zip(columns, lefts, widths, values, strict=True):
            value = fit_text(value, 8.0, width - 8)
            if align == "right":
                c.text(left + width - 4, y + 1.5, 8.0, value, align="right")
            else:
                c.text(left + 4, y + 1.5, 8.0, value)
        swatch_x = lefts[7] + 6
        c.gray(0.3)
        c.stroke_width(0.3)
        c.fill_rgb(row.rgba[:3])
        c.rect(swatch_x, y - 1, 26, 9, fill=True)
        y -= row_h
    c.gray(0.0)
    c.stroke_width(0.5)
    c.line(x0, y + row_h - 4, x1, y + row_h - 4)
    c.text(x0, y - 8, 8.5, f"Total: {total_parts} piezas.", bold=True)

    _title_block(c, info, "No aplica", sheet, sheets, "Lista de piezas")
    page = pdf.add_blank_page(page_size=(PAGE_W, PAGE_H))
    page.Contents = c.stream(pdf)
    page.Resources = Dictionary(Font=fonts)
    return page


def font_resources(pdf: pikepdf.Pdf) -> Dictionary:
    regular = pdf.make_indirect(
        Dictionary(Type=Name.Font, Subtype=Name.Type1, BaseFont=Name.Helvetica, Encoding=Name.WinAnsiEncoding)
    )
    bold = pdf.make_indirect(
        Dictionary(
            Type=Name.Font,
            Subtype=Name.Type1,
            BaseFont=Name("/Helvetica-Bold"),
            Encoding=Name.WinAnsiEncoding,
        )
    )
    return Dictionary(F1=regular, F2=bold)


# ------------------------------------------------------------------------------------------- detail sheets

DETAIL_COLUMNS, DETAIL_ROWS = 4, 2
DETAILS_PER_SHEET = DETAIL_COLUMNS * DETAIL_ROWS
DETAIL_ZONE = (34.0, 166.0, PAGE_W - 34.0, PAGE_H - 74.0)
# Axis names of the drawing (X length, Y depth, Z height).
AXIS_NAMES = ("largo X", "fondo Y", "alto Z")


@dataclass(frozen=True)
class DetailView:
    """One kind of part drawn alone, looking along its thinnest axis."""

    index: int  # row number in the parts list
    row: PartRow
    view: PlacedView
    axes: tuple[int, int, int]  # model axis shown horizontally, vertically, and the one along the view
    scale_n: float


def detail_axes(size: tuple[float, float, float]) -> tuple[str, tuple[int, int, int]]:
    """The view that shows the two largest dimensions of a part: ``front``, ``top`` or ``left``."""
    thinnest = min(range(3), key=lambda i: (size[i], -i))
    if thinnest == 2:
        return "top", (0, 1, 2)
    if thinnest == 1:
        return "front", (0, 2, 1)
    return "left", (1, 2, 0)


def detail_cell_size() -> tuple[float, float]:
    zx0, zy0, zx1, zy1 = DETAIL_ZONE
    return (zx1 - zx0) / DETAIL_COLUMNS, (zy1 - zy0) / DETAIL_ROWS


def detail_scale(u_mm: float, v_mm: float) -> float:
    """Largest standard scale (enlargement 2:1 or 5:1 allowed for small parts) that fits a detail cell."""
    cw, ch = detail_cell_size()
    box_w, box_h = cw - 2 * DIM_SPACE - 10, ch - DIM_SPACE - 58
    s_max = min(box_w / max(u_mm, 1e-3), box_h / max(v_mm, 1e-3))
    for n in (0.2, 0.5, *STANDARD_SCALES):
        if PT_PER_MM / n <= s_max:
            return float(n)
    n = float(STANDARD_SCALES[-1])
    while PT_PER_MM / n > s_max:
        n *= 2
    return n


def fmt_ratio(n: float) -> str:
    """``1:20``, or ``2:1`` and ``5:1`` for enlargements."""
    if n < 1:
        return f"{fmt_mm(1 / n)}:1"
    return fmt_scale(n)


def detail_sheet(
    pdf: pikepdf.Pdf,
    info: SheetInfo,
    details: Sequence[DetailView],
    fonts: Dictionary,
    sheet: int,
    sheets: int,
) -> pikepdf.Page:
    c = Canvas()
    images: dict[str, pikepdf.Object] = {}
    _frame(c)
    c.text(34.0, PAGE_H - 50.0, 14, f"Despiece: {info.product_name}", bold=True)
    c.text(
        34.0,
        PAGE_H - 65.0,
        8.5,
        "Una vista acotada por tipo de pieza, mirando a lo largo de su dimensión menor. "
        "Cada vista tiene su propia escala. Medidas en mm.",
    )
    cw, ch = detail_cell_size()
    zx0, _zy0, _zx1, zy1 = DETAIL_ZONE
    for i, detail in enumerate(details):
        col, line = i % DETAIL_COLUMNS, i // DETAIL_COLUMNS
        cx, cy = zx0 + col * cw, zy1 - (line + 1) * ch
        c.gray(0.75)
        c.stroke_width(0.3)
        c.rect(cx + 3, cy + 3, cw - 6, ch - 6)
        row = detail.row
        c.text(
            cx + 9, cy + ch - 17, 8.5, fit_text(f"{detail.index}. {row.label}", 8.5, cw - 18, True), bold=True
        )
        sub = f"Cantidad: {row.quantity}" + (f"  ·  {row.group}" if row.group else "")
        c.text(cx + 9, cy + ch - 28, 7.5, fit_text(sub, 7.5, cw - 18))
        s = PT_PER_MM / detail.scale_n
        view = detail.view
        w = (view.model_u[1] - view.model_u[0]) * s
        h = (view.model_v[1] - view.model_v[0]) * s
        left = cx + DIM_SPACE + 4 + (cw - 2 * DIM_SPACE - 8 - w) / 2
        bottom = cy + 40 + (ch - DIM_SPACE - 58 - h) / 2
        rect = _place_view(c, images, pdf, f"ImD{i}", view, s, left, bottom)
        hu, hv, depth_axis = detail.axes
        c.dim_horizontal(rect[0], rect[2], rect[3], rect[3] + 12, fmt_mm(row.size_mm[hu]))
        c.dim_vertical(rect[1], rect[3], rect[0], rect[0] - 12, fmt_mm(row.size_mm[hv]))
        c.text(
            cx + 9,
            cy + 22,
            7.5,
            f"{AXIS_NAMES[depth_axis].capitalize()}: {fmt_mm(row.size_mm[depth_axis])} mm   ·   {view.title}",
        )
        c.text(
            cx + 9,
            cy + 11,
            7.5,
            f"Escala {fmt_ratio(detail.scale_n)}   ·   "
            + fit_text(
                ", ".join(row.codes) if row.quantity <= 2 else f"{row.codes[0]} … {row.codes[-1]}",
                7.5,
                cw - 80,
            ),
        )
    _title_block(c, info, "Indicada en cada vista", sheet, sheets, "Despiece")
    page = pdf.add_blank_page(page_size=(PAGE_W, PAGE_H))
    page.Contents = c.stream(pdf)
    page.Resources = Dictionary(Font=fonts, XObject=Dictionary({f"/{k}": v for k, v in images.items()}))
    return page


@dataclass(frozen=True)
class Drawing:
    """Everything the PDF needs for the technical sheets of one combination."""

    info: SheetInfo
    views: Mapping[str, PlacedView]
    iso_png: Path
    scale_n: float
    part_labels: Mapping[str, str]
    details: Sequence[DetailView] = ()
    exploded_png: Path | None = None  # isometric render with the parts moved apart (despiece explosionado)
    datasheet: Sequence[tuple[str, str, str]] = ()  # mechatronic components (component, spec, quantity)
    gravity_mm: tuple[float, float, float] | None = None  # centre of gravity from the bounding-box corner
    gravity_note: str = ""  # how the centre of gravity was obtained (geometry only, or with component masses)
    nesting: NestingPlan | None = None  # board cutting plan (anidado de corte), when the model has boards


def datasheet_sheet(
    pdf: pikepdf.Pdf,
    info: SheetInfo,
    rows: Sequence[tuple[str, str, str]],
    gravity_mm: tuple[float, float, float] | None,
    size_mm: tuple[float, float, float],
    fonts: Dictionary,
    sheet: int,
    sheets: int,
    gravity_note: str = "",
) -> pikepdf.Page:
    """Mechatronic data sheet: component table and the centre of gravity of the modelled geometry."""
    c = Canvas()
    _frame(c)
    x0, x1 = 34.0, PAGE_W - 34.0
    c.text(x0, PAGE_H - 50.0, 14, f"Ficha técnica mecatrónica: {info.product_name}", bold=True)
    c.text(x0, PAGE_H - 65.0, 8.5, MECHATRONICS_NOTE)
    columns = [("Componente", 190.0, "left"), ("Especificación", 0.0, "left"), ("Cant.", 60.0, "right")]
    widths = [columns[0][1], x1 - x0 - 190.0 - 60.0, 60.0]
    lefts = [x0, x0 + widths[0], x0 + widths[0] + widths[1]]
    y = PAGE_H - 92.0
    row_h = 17.0
    c.fill_rgb((0.07, 0.09, 0.15))
    c.rect(x0, y - 4, x1 - x0, row_h, fill=True, stroke=False)
    for (title, _w, align), left, width in zip(columns, lefts, widths, strict=True):
        tx = left + width - 4 if align == "right" else left + 4
        c.raw(
            b"1 g BT /F2 8.2 Tf %.2f %.2f Td %s Tj ET\n"
            % (tx - (text_width(title, 8.2, True) if align == "right" else 0), y + 1.5, _pdf_text(title))
        )
    y -= row_h
    for i, row in enumerate(rows):
        if i % 2:
            c.fill_rgb((0.95, 0.96, 0.97))
            c.rect(x0, y - 4, x1 - x0, row_h, fill=True, stroke=False)
        for (_t, _w, align), left, width, value in zip(columns, lefts, widths, row, strict=True):
            value = fit_text(value, 8.5, width - 8)
            if align == "right":
                c.text(left + width - 4, y + 1.5, 8.5, value, align="right")
            else:
                c.text(left + 4, y + 1.5, 8.5, value)
        y -= row_h
    c.gray(0.0)
    c.stroke_width(0.5)
    c.line(x0, y + row_h - 4, x1, y + row_h - 4)
    y -= 14
    c.text(
        x0,
        y,
        10,
        "Centro de gravedad con masas de referencia"
        if gravity_note
        else "Centro de gravedad de la geometría modelada",
        bold=True,
    )
    if gravity_mm is not None:
        gx, gy, gz = gravity_mm
        c.text(
            x0,
            y - 15,
            9,
            f"X = {fmt_mm(gx)} mm   Y = {fmt_mm(gy)} mm   Z = {fmt_mm(gz)} mm   "
            f"(desde la esquina mínima de {fmt_mm(size_mm[0])} x {fmt_mm(size_mm[1])} x {fmt_mm(size_mm[2])} mm)",
        )
    c.text(
        x0,
        y - 30,
        8,
        gravity_note
        or "Calculado con las mallas del modelo (densidad uniforme). El centro de gravedad del producto completo "
        "depende de dónde se monten los componentes.",
    )
    _title_block(c, info, "No aplica", sheet, sheets, "Ficha técnica mecatrónica")
    page = pdf.add_blank_page(page_size=(PAGE_W, PAGE_H))
    page.Contents = c.stream(pdf)
    page.Resources = Dictionary(Font=fonts)
    return page


def nesting_sheet(
    pdf: pikepdf.Pdf, info: SheetInfo, plan: NestingPlan, fonts: Dictionary, sheet: int, sheets: int
) -> pikepdf.Page:
    """Board cutting plan: every standard sheet drawn to scale with its boards, and the usage figures."""
    c = Canvas()
    _frame(c)
    x0, x1 = 34.0, PAGE_W - 34.0
    c.text(x0, PAGE_H - 50.0, 14, f"Plan de corte de tableros: {info.product_name}", bold=True)
    c.text(
        x0,
        PAGE_H - 65.0,
        8.5,
        f"Hojas estándar de {fmt_mm(SHEET_LENGTH_MM)} x {fmt_mm(SHEET_WIDTH_MM)} mm, sierra de {fmt_mm(KERF_MM)} mm, "
        "piezas giradas 90° si conviene. Estimación de fabricación, no un programa de máquina.",
    )
    c.text(
        x0,
        PAGE_H - 80.0,
        10,
        f"{len(plan.sheets)} hoja(s) necesaria(s), aprovechamiento {plan.utilisation * 100:.0f} %",
        bold=True,
    )
    columns = 2 if len(plan.sheets) > 1 else 1
    cell_w = (x1 - x0 - 20.0 * (columns - 1)) / columns
    top = PAGE_H - 100.0
    # Every row of boards stays above the title block.
    rows_needed = max(1, math.ceil(min(len(plan.sheets), 6) / columns))
    cell_h = (top - TITLE_BLOCK[3] - 6.0) / rows_needed - 24.0
    scale = min(cell_w / SHEET_LENGTH_MM, cell_h / SHEET_WIDTH_MM)
    for index, one in enumerate(plan.sheets[:6]):
        col, row = index % columns, index // columns
        ox = x0 + col * (cell_w + 20.0)
        oy = top - (row + 1) * (SHEET_WIDTH_MM * scale + 24.0)
        c.gray(0.0, 1.0)
        c.stroke_width(0.8)
        c.rect(ox, oy, SHEET_LENGTH_MM * scale, SHEET_WIDTH_MM * scale)
        c.text(
            ox,
            oy + SHEET_WIDTH_MM * scale + 4,
            8,
            f"Hoja {index + 1}: tablero de {fmt_mm(one.thickness)} mm",
            bold=True,
        )
        for placed in one.pieces:
            px, py = ox + placed.x * scale, oy + placed.y * scale
            c.fill_rgb((0.86, 0.80, 0.66))
            c.gray(0.0)
            c.stroke_width(0.4)
            c.rect(px, py, placed.w * scale, placed.h * scale, fill=True)
            if placed.w * scale > 50 and placed.h * scale > 10:
                label = fit_text(placed.board.label, 6.5, placed.w * scale - 4)
                c.text(px + 2, py + placed.h * scale / 2 - 2, 6.5, label)
    if len(plan.sheets) > 6:
        c.text(x0, 60.0, 8, f"... y {len(plan.sheets) - 6} hoja(s) más con el mismo criterio.")
    if plan.oversize:
        names = ", ".join(f"{b.label} ({fmt_mm(b.length)} mm)" for b in plan.oversize)
        c.text(x0, 48.0, 8, fit_text(f"Exceden la hoja y se unen o se piden a medida: {names}", 8, x1 - x0))
    _title_block(c, info, "No aplica", sheet, sheets, "Plan de corte de tableros")
    page = pdf.add_blank_page(page_size=(PAGE_W, PAGE_H))
    page.Contents = c.stream(pdf)
    page.Resources = Dictionary(Font=fonts)
    return page


def exploded_model(model: Model, factor: float = 0.7) -> Model:
    """The model with every part moved away from the centre of the whole, in a straight line.

    A part moves ``factor`` times the vector from the centre of the model to its own centre, so the parts keep
    their orientation and size and only the gaps between them open (despiece explosionado).
    """
    if not model.parts:
        return model
    boxes = [(p.vertices.min(axis=0), p.vertices.max(axis=0)) for p in model.parts]
    low = np.min([b[0] for b in boxes], axis=0)
    high = np.max([b[1] for b in boxes], axis=0)
    centre = (low + high) / 2.0
    moved = []
    for part, (lo, hi) in zip(model.parts, boxes, strict=True):
        shift = ((lo + hi) / 2.0 - centre) * factor
        moved.append(replace(part, vertices=part.vertices + shift))
    return Model(name=model.name, parts=moved)


def exploded_sheet(
    pdf: pikepdf.Pdf,
    info: SheetInfo,
    rows: Sequence[PartRow],
    png: Path,
    fonts: Dictionary,
    sheet: int,
    sheets: int,
) -> pikepdf.Page:
    """Exploded isometric view (not to scale) with a colour key of the kinds of part and their quantity."""
    c = Canvas()
    _frame(c)
    x0 = 34.0
    c.text(x0, PAGE_H - 50.0, 14, f"Despiece explosionado: {info.product_name}", bold=True)
    c.text(
        x0,
        PAGE_H - 65.0,
        8.5,
        "Vista isométrica sin escala: cada pieza se separa del centro del conjunto en línea recta.",
    )
    xobj, iw, ih = image_xobject(pdf, png)
    key_w = 190.0
    area_w, area_h = PAGE_W - 2 * x0 - key_w - 10, PAGE_H - 175.0
    k = min(area_w / iw, area_h / ih)
    w, h = iw * k, ih * k
    iy = 100.0 + (area_h - h) / 2
    c.image("ImX", x0, iy, w, h)
    kx = PAGE_W - x0 - key_w
    ky = PAGE_H - 100.0
    c.text(kx, ky, 9, "Piezas (color y cantidad)", bold=True)
    ky -= 16
    for row in rows[:28]:
        c.gray(0.3)
        c.stroke_width(0.3)
        c.fill_rgb(row.rgba[:3])
        c.rect(kx, ky - 1, 14, 8, fill=True)
        c.gray(0.0)
        c.text(kx + 20, ky, 7.8, fit_text(f"{row.quantity} x {row.label}", 7.8, key_w - 22))
        ky -= 12.5
    _title_block(c, info, "No aplica", sheet, sheets, "Despiece explosionado")
    page = pdf.add_blank_page(page_size=(PAGE_W, PAGE_H))
    page.Contents = c.stream(pdf)
    page.Resources = Dictionary(Font=fonts, XObject=Dictionary({"/ImX": xobj}))
    return page


def drawing_sheet_count(model: Model, drawing: Drawing) -> int:
    rows = part_rows(model, drawing.part_labels)
    n_details = -(-len(drawing.details) // DETAILS_PER_SHEET)
    return (
        1
        + parts_sheets(rows)
        + n_details
        + (1 if drawing.exploded_png is not None else 0)
        + (1 if drawing.datasheet else 0)
        + (1 if drawing.nesting is not None else 0)
    )


def add_drawing_pages(pdf: pikepdf.Pdf, model: Model, drawing: Drawing, fonts: Dictionary) -> int:
    """Add the general sheet, the parts list and the detail sheets. Return the number of sheets in the
    document, counting the 3D page that follows."""
    rows = part_rows(model, drawing.part_labels)
    n_list = parts_sheets(rows)
    sheets = drawing_sheet_count(model, drawing) + 1
    general_sheet(
        pdf, model, drawing.info, drawing.views, drawing.iso_png, drawing.scale_n, fonts, sheets, len(rows)
    )
    for i in range(n_list):
        chunk = rows[i * PARTS_PER_SHEET : (i + 1) * PARTS_PER_SHEET]
        parts_sheet(pdf, drawing.info, chunk, i * PARTS_PER_SHEET + 1, fonts, 2 + i, sheets, len(model.parts))
    details = list(drawing.details)
    for j in range(0, len(details), DETAILS_PER_SHEET):
        sheet = 2 + n_list + j // DETAILS_PER_SHEET
        detail_sheet(pdf, drawing.info, details[j : j + DETAILS_PER_SHEET], fonts, sheet, sheets)
    if drawing.exploded_png is not None:
        exploded_sheet(
            pdf,
            drawing.info,
            rows,
            drawing.exploded_png,
            fonts,
            sheets - 1 - (1 if drawing.datasheet else 0) - (1 if drawing.nesting is not None else 0),
            sheets,
        )
    if drawing.datasheet:
        datasheet_sheet(
            pdf,
            drawing.info,
            drawing.datasheet,
            drawing.gravity_mm,
            overall_size(model),
            fonts,
            sheets - 1 - (1 if drawing.nesting is not None else 0),
            sheets,
            drawing.gravity_note,
        )
    if drawing.nesting is not None:
        nesting_sheet(pdf, drawing.info, drawing.nesting, fonts, sheets - 1, sheets)
    return sheets


def envelope(
    model: Model, right: np.ndarray, up: np.ndarray
) -> tuple[tuple[float, float], tuple[float, float]]:
    allv = np.concatenate([p.vertices for p in model.parts])
    u, v = allv @ right, allv @ up
    return (float(u.min()), float(u.max())), (float(v.min()), float(v.max()))
