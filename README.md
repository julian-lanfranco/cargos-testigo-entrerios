# Cargos testigo de Entre Ríos vs variables macro

Mide la evolución de los **cargos testigo** que publica la provincia de Entre Ríos (26 cargos de 6 escalafones, trimestral desde marzo 2023) contra distintas variables. Primera variable: **IPC de INDEC** (nacional y región Pampeana).

## Estructura

```
cargos-testigo-vs-ipc/
├── data/
│   ├── cargos_testigo_raw.json   # {periodo: {escalafon: {b:[brutos], n:[netos]}}}
│   ├── cargos_testigo.csv        # mismo dato en formato largo
│   ├── ipc_indec.json            # IPC nivel general (nacional, Pampeana), mensual
│   └── jubilaciones_cajajper.json # haber promedio por escalafón (Caja de Jubilaciones ER)
├── scripts/
│   ├── extraer_cargos_testigo.js # se corre en la consola del portal ER
│   └── build_portal.py           # inyecta data/ en el template y genera web/index.html
└── web/
    ├── template.html             # portal (HTML+JS sin dependencias)
    └── index.html                # portal con datos embebidos (generado)
```

## Fuentes

- Jubilaciones: Informe Estadístico Mensual de la Caja de Jubilaciones y Pensiones de Entre Ríos, Cuadros 1.2 y 1.3 — `https://www.cajajper.gov.ar/secciones/estadisticas/pdf/{Mes}{Año}.pdf`. Los informes de mar-23 a mar-25 (salvo jun-23) ya no están en el sitio: la serie tiene ese hueco.

- Cargos testigo: https://portal.entrerios.gov.ar/haciendayfinanzas/analisisfiscal/ps/cargostestigo/6903
  (API: `POST /api/public/contenido/carpetas` y `POST /api/public/contenido/archivo`, PDFs en base64).
- IPC: API de Series de Tiempo — `https://apis.datos.gob.ar/series/api/series/?ids=148.3_INIVELNAL_DICI_M_26,148.3_INIVELANA_DICI_M_26&start_date=2022-12-01&format=json`

## Actualizar

1. Correr `scripts/extraer_cargos_testigo.js` en la consola del portal y guardar el JSON en `data/cargos_testigo_raw.json`.
2. Bajar la URL del IPC y reemplazar `data` en `data/ipc_indec.json`.
3. `python3 scripts/build_portal.py`

## Agregar una variable nueva (RIPTE, CBT, salario mínimo, dólar…)

En `web/template.html`, objeto `VARS`: cada variable es `{nombre, corto, id, serie: {"AAAA-MM": valor}}`. Todo el portal (selector, gráfico, KPIs, ranking, tabla) la toma automáticamente.

## Cálculo

Inflación del período = IPC_fin / IPC_(mes anterior al inicio) − 1 (incluye la inflación del mes inicial; dic-23→sep-26 = 344,4%).
Variación real = (W_fin / W_ini) / (1 + inflación del período) − 1.
