"""Board cutting plan (anidado de corte): lays the flat board parts of a model out on standard sheets.

A part is a board when it is a thin slab: its thinnest side is at most ``MAX_THICKNESS_MM`` and its second side
is at least ``MIN_SLENDERNESS`` times that thickness (legs, screws and tubes are not boards). Boards of the same
thickness are nested together with a shelf (guillotine) heuristic: sorted by height, placed in rows across the
sheet, each row as high as its tallest board, with a saw kerf between pieces. Boards may be rotated 90 degrees.
It is a manufacturing estimate for the quotation, not a cutting-machine program.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from catalog_builder.mesh import Model

SHEET_LENGTH_MM = 2440.0
SHEET_WIDTH_MM = 1220.0
KERF_MM = 3.0
MAX_THICKNESS_MM = 50.0
MIN_SLENDERNESS = 4.0


@dataclass(frozen=True)
class Board:
    name: str
    label: str
    length: float  # long side, mm
    width: float  # short side, mm
    thickness: float  # mm


@dataclass(frozen=True)
class Placed:
    board: Board
    x: float
    y: float
    w: float  # size on the sheet (after rotation)
    h: float


@dataclass(frozen=True)
class Sheet:
    thickness: float
    pieces: tuple[Placed, ...]

    @property
    def used_area(self) -> float:
        return sum(p.w * p.h for p in self.pieces)


@dataclass(frozen=True)
class NestingPlan:
    sheets: tuple[Sheet, ...]
    oversize: tuple[Board, ...]  # boards that do not fit a sheet: they need a joint or a different stock

    @property
    def utilisation(self) -> float:
        area = len(self.sheets) * SHEET_LENGTH_MM * SHEET_WIDTH_MM
        return sum(s.used_area for s in self.sheets) / area if area else 0.0


def boards_of(model: Model, labels: Mapping[str, str]) -> list[Board]:
    """The flat board parts of the model with their three sides (mm)."""
    out: list[Board] = []
    for part in model.parts:
        size = np.sort(part.vertices.max(axis=0) - part.vertices.min(axis=0))
        thickness, width, length = float(size[0]), float(size[1]), float(size[2])
        if 1.0 <= thickness <= MAX_THICKNESS_MM and width >= MIN_SLENDERNESS * thickness:
            out.append(Board(part.name, labels.get(part.name, part.name), length, width, thickness))
    return out


def _nest_group(boards: list[Board], thickness: float) -> list[Sheet]:
    ordered = sorted(boards, key=lambda b: (-b.width, -b.length))
    sheets: list[list[Placed]] = []
    rows: list[list[float]] = []  # per sheet: [y of the open row, height of the open row, x cursor]
    for board in ordered:
        w, h = board.length, board.width  # long side along the sheet length
        placed = False
        for index, sheet in enumerate(sheets):
            y, row_h, x = rows[index]
            if x + w <= SHEET_LENGTH_MM and y + max(row_h, h) <= SHEET_WIDTH_MM:
                sheet.append(Placed(board, x, y, w, h))
                rows[index] = [y, max(row_h, h), x + w + KERF_MM]
                placed = True
                break
            if y + row_h + KERF_MM + h <= SHEET_WIDTH_MM and w <= SHEET_LENGTH_MM:
                y2 = y + row_h + KERF_MM
                sheet.append(Placed(board, 0.0, y2, w, h))
                rows[index] = [y2, h, w + KERF_MM]
                placed = True
                break
        if not placed:
            sheets.append([Placed(board, 0.0, 0.0, w, h)])
            rows.append([0.0, h, w + KERF_MM])
    return [Sheet(thickness, tuple(s)) for s in sheets]


def plan_cuts(model: Model, labels: Mapping[str, str]) -> NestingPlan | None:
    """Cutting plan of the model, or None when it has no board parts."""
    boards = boards_of(model, labels)
    if not boards:
        return None
    fits = [b for b in boards if b.length <= SHEET_LENGTH_MM and b.width <= SHEET_WIDTH_MM]
    oversize = tuple(b for b in boards if b not in fits)
    groups: dict[float, list[Board]] = {}
    for board in fits:
        groups.setdefault(round(board.thickness), []).append(board)
    sheets: list[Sheet] = []
    for thickness in sorted(groups):
        sheets.extend(_nest_group(groups[thickness], float(thickness)))
    return NestingPlan(tuple(sheets), oversize)
