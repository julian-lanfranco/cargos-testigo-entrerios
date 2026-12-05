// Extracción de cargos testigo desde el portal de Entre Ríos.
// El portal es una SPA: los PDF se piden a la API pública y se leen con el pdf.js que la propia página ya carga.
// Uso: abrir https://portal.entrerios.gov.ar/haciendayfinanzas/analisisfiscal/ps/cargostestigo/6903
//      en un navegador, pegar este script en la consola y copiar el JSON que imprime a data/cargos_testigo_raw.json
//
// Listado de archivos: POST /api/public/contenido/carpetas  {id_contenido: 6903}  -> data[].archivos[].multimedia_id
// Descarga (base64):   POST /api/public/contenido/archivo   {multimedia_id, ext:'pdf'}

(async () => {
  const carpetas = await fetch('/api/public/contenido/carpetas', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id_contenido: 6903 })
  }).then(r => r.json());
  const MESES = { marzo: '03', junio: '06', septiembre: '09', diciembre: '12' };
  const ids = {};
  for (const c of carpetas.data) for (const a of c.archivos) {
    const m = a.descripcion.match(/(marzo|junio|septiembre|diciembre)\s+(\d{4})/i);
    if (m) ids[`${m[2]}-${MESES[m[1].toLowerCase()]}`] = a.multimedia_id;
  }
  const num = s => +s.replace(/\./g, '').replace(',', '.');
  const out = {};
  for (const [per, id] of Object.entries(ids)) {
    const b64 = await fetch('/api/public/contenido/archivo', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ multimedia_id: id, ext: 'pdf' })
    }).then(r => r.text());
    const doc = await pdfjsLib.getDocument({ data: Uint8Array.from(atob(b64), c => c.charCodeAt(0)) }).promise;
    out[per] = {};
    for (let p = 1; p <= doc.numPages; p++) {
      const tc = await (await doc.getPage(p)).getTextContent();
      const it = tc.items.filter(i => i.str.trim()).map(i => ({ x: i.transform[4], y: i.transform[5], s: i.str.trim() }));
      const txt = it.map(i => i.s).join(' ');
      if (!/CARGOS TESTIGO/i.test(txt)) continue;
      const esc = (txt.match(/ESCALAF[OÓ]N\s+([A-ZÁÉÍÓÚ]+)/i) || [])[1];
      const fila = lab => {
        const L = it.find(i => new RegExp(lab, 'i').test(i.s));
        if (!L) return [];
        return it.filter(i => Math.abs(i.y - L.y) < 9 && i.x > L.x + 50 && /^[\d.]+,\d\d$/.test(i.s) && i.s !== '0,00')
                 .sort((a, b) => a.x - b.x).map(i => num(i.s));
      };
      out[per][esc] = { b: fila('TOTAL SUELDO BRUTO'), n: fila('SUELDO NETO') };
    }
  }
  console.log(JSON.stringify(out));
})();
