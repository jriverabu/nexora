# -*- coding: utf-8 -*-
import sys, subprocess, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lib import *
import lib
from dg import timeline
import sec1, sec2, sec3, aportes

ROOT = "C:/Users/Juan/Documents/GitHub/cg2026/"
OUT = str(HERE.parent / "Nexora_Informe_Final.pdf")


def cpd():
    d = {}
    for r in ("backend", "frontend", "platform", "cad-worker"):
        out = subprocess.run(["git", "-C", ROOT + "marketplace-" + r, "log", "origin/main", "--format=%ad", "--date=short"], capture_output=True, text=True).stdout.split()
        d[r] = dict(collections.Counter(out))
    return d


TL = timeline(cpd())


def body():
    lib.reset_counters()
    toc = Listing([0, 1], S["toc0"]); lot = Listing([5], S["lof"]); lof = Listing([6], S["lof"])
    return (sec1.cover() + sec1.front(toc, lot, lof) + sec1.sec1_5(TL) + aportes.sec6() + sec2.sec6()
            + sec3.sec8_10() + sec3.refs() + sec3.annexes())


if __name__ == "__main__":
    body()
    story = body()
    doc = Doc(OUT)
    doc.multiBuild(story)
    print("OK", OUT)
