"""KiCad projects (schematic and routed board) of the two music boxes, from circuitos.py.

Run with the Python that ships with KiCad:

    & "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" docs/electronica/generar_kicad.py

It writes kicad/<name>/, runs ERC and DRC, compares the schematic netlist with circuitos.py and exports the
Gerber and drill files. It exits with an error when a net cannot be routed or a check finds errors.
"""

import heapq
import json
import math
import random
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from circuitos import ELECTRIC, MECHANICAL, nets  # noqa: E402

BIN = Path(sys.executable).parent
CLI = str(BIN / "kicad-cli.exe")
FOOTPRINTS = BIN.parent / "share/kicad/footprints"
MM = pcbnew.FromMM
GRID, CLEARANCE, VIA, DRILL = 0.25, 0.2, 0.8, 0.4
POWER = {"GND", "3V3", "VSYS", "VIN", "VF", "BAT+", "BAT-", "OUT+", "SW_OUT", "MOT-"}


def uid(*key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "nexora/" + "/".join(map(str, key))))


# --------------------------------------------------------------------------------------------------- schematic


def q(text):
    return '"' + str(text).replace('"', "'") + '"'


def schematic(circuit, name, folder):
    root = uid(name, "root")
    font = "(effects (font (size 1.27 1.27)))"
    symbols, items = [], []
    for ref, value, col, top, pins in circuit:
        lib = f"nexora:{ref}"
        rows = max(sum(x[0] == s for x in pins) for s in "LR")
        half_w, half_h = 12.7, rows * 1.27 + 1.27
        drawn, placed = [], []
        for side in "LR":
            for index, (_, number, pin_name, net) in enumerate([x for x in pins if x[0] == side]):
                px = -half_w - 2.54 if side == "L" else half_w + 2.54
                py = half_h - 2.54 - index * 2.54
                angle = 0 if side == "L" else 180
                drawn.append(f'(pin passive line (at {px:.2f} {py:.2f} {angle}) (length 2.54) '
                             f'(name {q(pin_name or "~")} {font}) (number {q(number)} {font}))')
                placed.append((side, number, px, py, net))
        symbols.append(f'(symbol {q(lib)} (in_bom yes) (on_board yes) '
                       f'(property "Reference" {q(ref)} (at 0 {half_h + 1.27:.2f} 0) {font}) '
                       f'(property "Value" {q(value)} (at 0 {-half_h - 1.27:.2f} 0) {font}) '
                       f'(symbol {q(ref + "_0_1")} (rectangle (start {-half_w} {half_h:.2f}) (end {half_w} {-half_h:.2f}) '
                       f'(stroke (width 0.254) (type default)) (fill (type background)))) '
                       f'(symbol {q(ref + "_1_1")} {" ".join(drawn)}))')
        # Grid of 1.27 mm so that pins and labels connect.
        x = round((50.8 + col * 76.2) / 1.27) * 1.27
        y = round((30 + top * 2.0 + half_h) / 1.27) * 1.27
        props = " ".join(f'(property {q(k)} {q(v)} (at {x:.2f} {y + dy:.2f} 0) {font})'
                         for k, v, dy in (("Reference", ref, -half_h - 1.27), ("Value", value, half_h + 1.27)))
        numbers = " ".join(f'(pin {q(n)} (uuid {q(uid(name, ref, n))}))' for _, n, _, _, _ in placed)
        items.append(f'(symbol (lib_id {q(lib)}) (at {x:.2f} {y:.2f} 0) (unit 1) (in_bom yes) (on_board yes) '
                     f'(uuid {q(uid(name, ref))}) {props} {numbers} (instances (project {q(name)} '
                     f'(path {q("/" + root)} (reference {q(ref)}) (unit 1)))))')
        for side, number, px, py, net in placed:
            ax, ay = x + px, y - py
            if net:
                angle, justify = (180, "right") if side == "L" else (0, "left")
                items.append(f'(global_label {q(net)} (shape passive) (at {ax:.2f} {ay:.2f} {angle}) '
                             f'(effects (font (size 1.27 1.27)) (justify {justify})) (uuid {q(uid(name, ref, number, "l"))}))')
            else:
                items.append(f'(no_connect (at {ax:.2f} {ay:.2f}) (uuid {q(uid(name, ref, number, "nc"))}))')
    text = (f'(kicad_sch (version 20231120) (generator "nexora") (uuid {q(root)}) (paper "A3") '
            f'(title_block (title {q("Nexora, " + name.replace("_", " "))}) (comment 1 "Reconstrucción; no son los archivos originales del autor")) '
            f'(lib_symbols {" ".join(symbols)}) {" ".join(items)} (sheet_instances (path "/" (page "1"))))')
    library = " ".join(x.replace('(symbol "nexora:', '(symbol "', 1) for x in symbols)
    (folder / "nexora.kicad_sym").write_text(f'(kicad_symbol_lib (version 20231120) (generator "nexora") {library})',
                                             encoding="utf-8")
    (folder / "sym-lib-table").write_text('(sym_lib_table (version 7) (lib (name "nexora") (type "KiCad") '
                                          '(uri "${KIPRJMOD}/nexora.kicad_sym") (options "") (descr "")))', encoding="utf-8")
    (folder / f"{name}.kicad_sch").write_text(text.replace(") (", ")\n("), encoding="utf-8")


# ------------------------------------------------------------------------------------------------------- board


def footprint(lib, name):
    part = pcbnew.FootprintLoad(str(FOOTPRINTS / f"{lib}.pretty"), name)
    if part is None:
        raise SystemExit(f"footprint not found: {lib}:{name}")
    return part


def header(count):
    return footprint("Connector_PinHeader_2.54mm", f"PinHeader_1x{count:02d}_P2.54mm_Vertical")


def pico(board):
    """Raspberry Pi Pico as two rows of 20 pads, 17.78 mm apart, numbered as on the module (USB end up)."""
    part = pcbnew.FOOTPRINT(board)
    for number in range(1, 41):
        pad = pcbnew.PAD(part)
        pad.SetNumber(str(number))
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetSize(pcbnew.VECTOR2I(MM(1.7), MM(1.7)))
        pad.SetDrillSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
        pad.SetLayerSet(pad.PTHMask())
        x, y = (0, (number - 1) * 2.54) if number <= 20 else (17.78, (40 - number) * 2.54)
        pad.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        part.Add(pad)
    return part


R = ("Resistor_SMD", "R_0805_2012Metric")
C = ("Capacitor_SMD", "C_0805_2012Metric")
D = ("Diode_SMD", "D_SOD-123")
# reference: (footprint, x, y, rotation, {circuit pin: pad})
MECHANICAL_BOARD = {
    "BT1": (2, 5, 12, 0, {"+": "1", "-": "2"}),
    "F1": (("Fuse", "Fuse_1812_4532Metric"), 11, 8, 0, {}),
    "D1": (D, 18, 8, 0, {"K": "1", "A": "2"}),
    "PS1": (3, 25, 5, 90, {}),
    "C1": (C, 17, 16, 90, {}),
    "U1": (("Package_SO", "SOIC-20W_7.5x12.8mm_P1.27mm"), 25, 20, 0, {}),
    "J1": (3, 11, 25, 90, {}),
    "S1": (2, 5, 21, 0, {}),
    "R1": (R, 36, 24, 0, {}),
    "R2": (R, 36, 28, 0, {}),
    "Q1": (("Package_TO_SOT_SMD", "SOT-23"), 42, 26, 0, {"G": "1", "S": "2", "D": "3"}),
    "M1": (6, 47, 8, 0, {}),
    "D2": (D, 39, 17, 90, {"K": "1", "A": "2"}),
}
ELECTRIC_BOARD = {
    "BT1": (2, 6, 8, 0, {"+": "1", "-": "2"}),
    "U2": (4, 6, 18, 0, {}),
    "SW1": (2, 6, 34, 0, {}),
    "D1": (D, 15, 30, 0, {"K": "1", "A": "2"}),
    "DS1": (4, 60, 6, 90, {}),
    "U1": ("pico", 26, 6, 0, {}),
    "U3": (7, 72, 18, 0, {"1": "7", "2": "6", "3": "3", "4": "2", "5": "1"}),
    **{f"S{i}": (("Button_Switch_THT", "SW_PUSH_6mm"), 11 + (i - 1) * 15, 62, 0, {}) for i in range(1, 6)},
}
BOARDS = {
    "caja_mecanica": (MECHANICAL, MECHANICAL_BOARD, 52.0, 36.0, set()),
    # The speaker is wired to the screw terminal of the amplifier module, not to this board.
    "caja_electrica": (ELECTRIC, ELECTRIC_BOARD, 86.0, 72.0, {"LS1"}),
}


def build_board(folder, name, circuit, places, width, height, off_board):
    board = pcbnew.NewBoard(str(folder / f"{name}.kicad_pcb"))
    codes = {}
    for net, pins in nets(circuit).items():
        if sum(p.split(".")[0] not in off_board for p in pins) < 2:
            continue
        item = pcbnew.NETINFO_ITEM(board, net)
        board.Add(item)
        codes[net] = item
    for ref, value, _, _, pins in circuit:
        if ref in off_board:
            continue
        kind, x, y, angle, mapping = places[ref]
        part = pico(board) if kind == "pico" else header(kind) if isinstance(kind, int) else footprint(*kind)
        part.SetReference(ref)
        part.SetValue(value)
        board.Add(part)
        part.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        part.SetOrientationDegrees(angle)
        part.Value().SetVisible(False)
        part.Reference().SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
        part.Reference().SetTextThickness(MM(0.12))
        by_pad = {mapping.get(number, number): net for _, number, _, net in pins}
        for pad in part.Pads():
            net = by_pad.get(pad.GetNumber())
            if net in codes:
                pad.SetNet(codes[net])
    for index, (x, y) in enumerate(((3, 3), (width - 3, 3), (width - 3, height - 3), (3, height - 3)), 1):
        hole = footprint("MountingHole", "MountingHole_2.7mm_M2.5")
        hole.SetReference(f"H{index}")
        board.Add(hole)
        hole.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        hole.Reference().SetVisible(False)
        hole.Value().SetVisible(False)
        for pad in hole.Pads():
            pad.SetLocalClearance(MM(0.6))  # keeps the ground plane away from the screw
    corners = [(0, 0), (width, 0), (width, height), (0, height)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        edge = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        edge.SetStart(pcbnew.VECTOR2I(MM(ax), MM(ay)))
        edge.SetEnd(pcbnew.VECTOR2I(MM(bx), MM(by)))
        edge.SetLayer(pcbnew.Edge_Cuts)
        edge.SetWidth(MM(0.1))
        board.Add(edge)
    note = pcbnew.PCB_TEXT(board)
    note.SetText(f"Nexora {name.replace('_', ' ')} - reconstruccion")
    note.SetPosition(pcbnew.VECTOR2I(MM(width / 2), MM(height - 1.5)))
    note.SetLayer(pcbnew.F_SilkS)
    note.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
    note.SetTextThickness(MM(0.12))
    board.Add(note)
    return board, codes


# ------------------------------------------------------------------------------------------------------ router


def pads_of(board):
    out = []
    for part in board.GetFootprints():
        for pad in part.Pads():
            box = pad.GetBoundingBox()
            rect = tuple(pcbnew.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom()))
            position = pad.GetPosition()
            layers = (0, 1) if pad.HasHole() else (0,)
            out.append((pad.GetNetname(), rect, (pcbnew.ToMM(position.x), pcbnew.ToMM(position.y)), layers))
    return out


def cells_within(rect, margin, columns, rows):
    left, top, right, bottom = rect
    for i in range(max(0, math.ceil((left - margin) / GRID)), min(columns, int((right + margin) / GRID) + 1)):
        for j in range(max(0, math.ceil((top - margin) / GRID)), min(rows, int((bottom + margin) / GRID) + 1)):
            yield i, j


def route(pads, width, height, order, widths):
    """Two layer maze router. Returns (segments, vias) or the name of the net that did not fit."""
    columns, rows = int(width / GRID) + 1, int(height / GRID) + 1
    segments, vias, wires = [], [], []  # wires: (net, layer, i, j, half width)
    for net in order:
        half = widths[net] / 2
        blocked, no_via = [set(), set()], set()
        border = int((0.5 + half) / GRID)
        for i in range(columns):
            for j in range(rows):
                if i < border or j < border or i >= columns - border or j >= rows - border:
                    blocked[0].add((i, j))
                    blocked[1].add((i, j))
        for other, rect, _, layers in pads:
            if other == net and net:
                continue
            for layer in layers:
                blocked[layer].update(cells_within(rect, CLEARANCE + half + 0.05, columns, rows))
            no_via.update(cells_within(rect, CLEARANCE + VIA / 2 + 0.05, columns, rows))
        for _, rect, _, _ in pads:  # no vias inside pads of any net
            no_via.update(cells_within(rect, VIA / 2, columns, rows))
        for other, layer, i, j, other_half in wires:
            x, y = i * GRID, j * GRID
            for reach, target in ((other_half + half + CLEARANCE, blocked[layer]), (other_half + VIA / 2 + CLEARANCE, no_via)):
                target.update((a, b) for a, b in cells_within((x, y, x, y), reach, columns, rows)
                              if math.hypot(a * GRID - x, b * GRID - y) < reach)
        terminals = [(centre, layers) for other, _, centre, layers in pads if other == net]
        tree = {(layer, round(terminals[0][0][0] / GRID), round(terminals[0][0][1] / GRID)) for layer in terminals[0][1]}
        ends = {(round(terminals[0][0][0] / GRID), round(terminals[0][0][1] / GRID)): terminals[0][0]}
        for centre, layers in terminals[1:]:
            ci, cj = round(centre[0] / GRID), round(centre[1] / GRID)
            ends[(ci, cj)] = centre
            goals = {(layer, ci, cj) for layer in layers}
            queue = [(0, 0, node, None) for node in tree]
            came = {}
            while queue:
                _, cost, node, parent = heapq.heappop(queue)
                if node in came:
                    continue
                came[node] = parent
                if node in goals:
                    break
                layer, i, j = node
                steps = [((layer, i + di, j + dj), math.hypot(di, dj))
                         for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))]
                if (i, j) not in no_via and (i, j) not in blocked[1 - layer]:
                    steps.append(((1 - layer, i, j), 6))
                for nxt, step in steps:
                    l2, a, b = nxt
                    if 0 <= a < columns and 0 <= b < rows and nxt not in came and ((a, b) not in blocked[l2] or nxt in goals):
                        total = cost + step
                        heapq.heappush(queue, (total + math.hypot(a - ci, b - cj), total, nxt, node))
            else:
                return net
            path = [node]
            while came[path[-1]] is not None:
                path.append(came[path[-1]])
            tree.update(path)
            start = 0
            for k in range(1, len(path)):
                (la, ia, ja), (lb, ib, jb) = path[k - 1], path[k]
                wires.append((net, lb, ib, jb, half))
                wires.append((net, la, ia, ja, half))
                if la != lb:
                    vias.append((net, ia * GRID, ja * GRID))
                    wires.extend((net, layer, ia, ja, VIA / 2) for layer in (0, 1))
                turn = k == len(path) - 1
                if not turn:
                    lc, ic, jc = path[k + 1]
                    turn = (lc - lb, ic - ib, jc - jb) != (lb - la, ib - ia, jb - ja)
                if turn:
                    layer, i0, j0 = path[start]
                    if (i0, j0) != (ib, jb) and layer == lb:
                        a = ends.get((i0, j0), (i0 * GRID, j0 * GRID))
                        b = ends.get((ib, jb), (ib * GRID, jb * GRID))
                        segments.append((net, lb, a, b))
                    start = k
    return segments, vias


def add_tracks(board, codes, pads, width, height):
    widths = {net: 0.5 if net in POWER else 0.3 for net in codes}
    span = {}
    for net in codes:
        points = [c for other, _, c, _ in pads if other == net]
        span[net] = max(p[0] for p in points) - min(p[0] for p in points) + max(p[1] for p in points) - min(p[1] for p in points)
    order = sorted(codes, key=lambda n: (n == "GND", span[n]))
    shuffle = random.Random(1)
    for attempt in range(60):
        result = route(pads, width, height, order, widths)
        if not isinstance(result, str):
            break
        order.remove(result)
        order.insert(0, result)
        if attempt % 7 == 6:
            shuffle.shuffle(order)
        if attempt == 30:
            widths = {net: 0.4 if net in POWER else 0.25 for net in codes}
    else:
        raise SystemExit(f"could not route: {result}")
    segments, vias = result
    layer_id = (pcbnew.F_Cu, pcbnew.B_Cu)
    for net, layer, a, b in segments:
        track = pcbnew.PCB_TRACK(board)
        track.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1])))
        track.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
        track.SetWidth(MM(widths[net]))
        track.SetLayer(layer_id[layer])
        track.SetNet(codes[net])
        board.Add(track)
    for net, x, y in vias:
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
        via.SetWidth(MM(VIA))
        via.SetDrill(MM(DRILL))
        via.SetNet(codes[net])
        board.Add(via)
    return len(segments), len(vias)


def ground_plane(board, net, width, height):
    zone = pcbnew.ZONE(board)
    zone.SetLayer(pcbnew.B_Cu)
    zone.SetNet(net)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in ((0.5, 0.5), (width - 0.5, 0.5), (width - 0.5, height - 0.5), (0.5, height - 0.5)):
        outline.Append(MM(x), MM(y))
    board.Add(zone)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


# ------------------------------------------------------------------------------------------------------ checks


def cli(*args):
    done = subprocess.run([CLI, *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise SystemExit(f"kicad-cli {' '.join(map(str, args[:3]))}: {done.stdout} {done.stderr}")


def report(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    found = list(data.get("violations", [])) + list(data.get("unconnected_items", []))
    found += [v for sheet in data.get("sheets", []) for v in sheet.get("violations", [])]
    return found


def schematic_netlist(path):
    text = path.read_text(encoding="utf-8")
    found = {}
    for block in re.split(r"\(net\s*\(code", text)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', block).group(1)
        nodes = re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', block)
        if not name.startswith("unconnected-"):
            found[name] = sorted(f"{r}.{p}" for r, p in nodes)
    return found


def main():
    summary = {}
    for name, (circuit, places, width, height, off_board) in BOARDS.items():
        folder = HERE / "kicad" / name
        shutil.rmtree(folder, ignore_errors=True)
        (folder / "fabricacion").mkdir(parents=True)
        (folder / f"{name}.kicad_pro").write_text(json.dumps({"meta": {"version": 1}}), encoding="utf-8")
        schematic(circuit, name, folder)
        netlist = folder / "netlist.net"
        cli("sch", "export", "netlist", "-o", netlist, folder / f"{name}.kicad_sch")
        expected = {net: sorted(pins) for net, pins in nets(circuit).items()}
        if schematic_netlist(netlist) != expected:
            raise SystemExit(f"{name}: the schematic netlist differs from circuitos.py: {schematic_netlist(netlist)}")
        netlist.unlink()
        erc = folder / "erc.json"
        cli("sch", "erc", "--format", "json", "--severity-error", "-o", erc, folder / f"{name}.kicad_sch")

        board, codes = build_board(folder, name, circuit, places, width, height, off_board)
        pads = pads_of(board)
        tracks, vias = add_tracks(board, codes, pads, width, height)
        ground_plane(board, codes["GND"], width, height)
        target = folder / f"{name}.kicad_pcb"
        pcbnew.SaveBoard(str(target), board)
        drc = folder / "drc.json"
        cli("pcb", "drc", "--format", "json", "--severity-error", "-o", drc, target)
        summary[name] = {"erc": len(report(erc)), "drc": len(report(drc)), "pistas": tracks, "vias": vias,
                         "medidas_mm": [width, height]}
        print(name, summary[name])
        if summary[name]["erc"] or summary[name]["drc"]:
            for item in (report(erc) + report(drc))[:12]:
                print(" ", item.get("type"), item.get("description"),
                      [(i.get("description"), i.get("pos")) for i in item.get("items", [])])
            continue
        out = folder / "fabricacion"
        cli("pcb", "export", "gerbers", "--layers", "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,Edge.Cuts", "-o", out, target)
        cli("pcb", "export", "drill", "-o", str(out) + "/", target)
        cli("pcb", "export", "step", "--force", "--subst-models", "-o", folder / f"{name}.step", target)
        cli("pcb", "render", "-o", folder / f"{name}.png", target)
        shutil.make_archive(str(folder / f"{name}_gerber"), "zip", out)
    if any(s["erc"] or s["drc"] for s in summary.values()):
        raise SystemExit("hay errores de ERC o DRC")
    (HERE / "kicad" / "resumen.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
