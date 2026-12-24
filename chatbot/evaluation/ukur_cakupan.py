"""Summarize raw NLU decisions separately from public response handling."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def ratio(a, b):
    return f"{a / b:.2%}" if b else "n/a"


def report(name):
    with (ROOT / f"baru-{name}.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    print(name, len(rows))
    for field in ("prediksi", "hasil"):
        pairs = [(r["target"] == "luar_domain", r[field] == "luar_domain") for r in rows]
        tp, fn, fp, tn = (pairs.count(pair) for pair in [
            (True, True), (True, False), (False, True), (False, False)])
        print(field, "TP FN FP TN", tp, fn, fp, tn,
              "precision", ratio(tp, tp + fp), "recall", ratio(tp, tp + fn),
              "F1", ratio(2 * tp, 2 * tp + fp + fn))
    print("Intent", ratio(sum(int(r["intent"]) for r in rows), len(rows)),
          "Respons", ratio(sum(int(r["tepat"]) for r in rows), len(rows)))
    return [(r["pertanyaan"], r["target"], r["harapan"], r["detail"]) for r in rows]


if __name__ == "__main__":
    old = report("cakupan_v4")
    new = report("cakupan_v5")
    if old != new:
        raise ValueError("Pertanyaan atau label kedua paket berbeda")
    if (ROOT / "baru-uji_akhir.csv").exists():
        report("uji_akhir")
    if (ROOT / "baru-pasangan_v6.csv").exists():
        if report("pasangan_v5") != report("pasangan_v6"):
            raise ValueError("Label atau urutan paket pembanding v6 berbeda")
    if (ROOT / "baru-konfirmasi_v6.csv").exists():
        report("konfirmasi_v6")
    if (ROOT / "baru-general_v7.csv").exists():
        if report("general_v6") != report("general_v7"):
            raise ValueError("Label atau urutan paket generalisasi berbeda")
    if (ROOT / "baru-kontras_v8.csv").exists():
        if report("kontras_v7") != report("kontras_v8"):
            raise ValueError("Pertanyaan atau label paket V8 berbeda")
