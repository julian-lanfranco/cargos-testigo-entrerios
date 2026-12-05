"""Arma web/index.html inyectando los datos de data/ en web/template.html.

Uso:  python3 scripts/build_portal.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
cargos = json.loads((ROOT / "data/cargos_testigo_raw.json").read_text(encoding="utf-8"))
ipc = json.loads((ROOT / "data/ipc_indec.json").read_text(encoding="utf-8"))
jub = json.loads((ROOT / "data/jubilaciones_cajajper.json").read_text(encoding="utf-8"))

html = (ROOT / "web/template.html").read_text(encoding="utf-8")
html = html.replace("/*CARGOS*/null", json.dumps(cargos, separators=(",", ":")))
html = html.replace("/*JUB*/null", json.dumps(jub, ensure_ascii=False, separators=(",", ":")))
html = html.replace("/*IPC*/null", json.dumps(ipc, ensure_ascii=False, separators=(",", ":")))
(ROOT / "web/index.html").write_text(html, encoding="utf-8")

# CSV largo para análisis externo
rows = ["periodo,escalafon,indice_cargo,sueldo_bruto,sueldo_neto"]
for per in sorted(cargos):
    for esc, v in cargos[per].items():
        for k, (b, n) in enumerate(zip(v["b"], v["n"])):
            rows.append(f"{per},{esc},{k},{b},{n}")
(ROOT / "data/cargos_testigo.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("OK:", ROOT / "web/index.html")
