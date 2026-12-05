"""Tests de consistencia de data/cargos_testigo_raw.json (extraído de los PDF de cargos testigo)."""
import json, statistics
from pathlib import Path
D = json.loads((Path(__file__).parent.parent / "data/cargos_testigo_raw.json").read_text())
ESPERADO = {"GENERAL":4,"SEGURIDAD":4,"SALUD":4,"JUSTICIA":6,"VIAL":4,"DOCENTE":4}
problemas, avisos = [], []

# 1. Estructura: 15 períodos, 6 escalafones, cantidad de cargos correcta
per = sorted(D)
if len(per) != 15: problemas.append(f"Se esperaban 15 períodos, hay {len(per)}")
for p in per:
    for e, n in ESPERADO.items():
        v = D[p].get(e)
        if not v: problemas.append(f"{p} {e}: falta"); continue
        if len(v["b"]) != n or len(v["n"]) != n:
            problemas.append(f"{p} {e}: {len(v['b'])} brutos / {len(v['n'])} netos (esperado {n})")

# 2. Neto < bruto y relación neto/bruto razonable (aportes ~17-24%)
ratios = []
for p in per:
    for e in ESPERADO:
        for k, (b, n) in enumerate(zip(D[p][e]["b"], D[p][e]["n"])):
            r = n / b; ratios.append((r, p, e, k))
            if n >= b: problemas.append(f"{p} {e} cargo {k}: neto {n} >= bruto {b}")
            elif not 0.72 <= r <= 0.86: avisos.append(f"{p} {e} cargo {k}: neto/bruto = {r:.3f} (fuera de lo habitual)")

# 3. Saltos raros entre trimestres (bajas nominales o subas > 60%)
for e, n in ESPERADO.items():
    for k in range(n):
        for a, b in zip(per, per[1:]):
            x, y = D[a][e]["b"][k], D[b][e]["b"][k]
            if y < x: avisos.append(f"{e} cargo {k}: el bruto BAJA de {a} ({x:,.0f}) a {b} ({y:,.0f})")
            elif y == x: avisos.append(f"{e} cargo {k}: bruto idéntico en {a} y {b} ({x:,.0f})")
            elif y / x > 1.6: avisos.append(f"{e} cargo {k}: suba de {(y/x-1)*100:.0f}% entre {a} y {b}")

# 4. Contra el texto completo del PDF de septiembre 2026 (Escalafón General), leído el 5-dic-2026
pdf = {"A":[1336374.85,1203250.13,1484636.48,1583894.48],"B":[0,159478.12,653145.93,1153483.05],
       "C":[1336374.85,1362728.25,2137782.41,2737377.53],"D":[261619.15,267456.43,439130.93,571941.25],
       "E":[1074755.69,1095271.82,1698651.48,2165436.28]}
for k in range(4):
    if abs(pdf["A"][k]+pdf["B"][k]-pdf["C"][k]) > 0.02: problemas.append(f"PDF sep-26 General cargo {k}: A+B != C")
    if abs(pdf["C"][k]-pdf["D"][k]-pdf["E"][k]) > 0.02: problemas.append(f"PDF sep-26 General cargo {k}: C-D != E")
    if D["2026-09"]["GENERAL"]["b"][k] != pdf["C"][k]: problemas.append(f"sep-26 General cargo {k}: bruto en datos != PDF")
    if D["2026-09"]["GENERAL"]["n"][k] != pdf["E"][k]: problemas.append(f"sep-26 General cargo {k}: neto en datos != PDF")

print(f"Valores revisados: {sum(len(D[p][e]['b'])*2 for p in per for e in ESPERADO)}")
print(f"neto/bruto: mín {min(ratios)[0]:.3f} ({min(ratios)[1:]}), máx {max(ratios)[0]:.3f} ({max(ratios)[1:]}), mediana {statistics.median(r[0] for r in ratios):.3f}")
print("\nPROBLEMAS:" if problemas else "\nPROBLEMAS: ninguno")
for x in problemas: print("  -", x)
print(f"\nAVISOS ({len(avisos)}):")
for x in avisos: print("  -", x)
