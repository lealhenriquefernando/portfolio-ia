// Apoio às telas de IA. Os gráficos vêm do bi.js, o mesmo do portfólio de BI.
const IA = (() => {
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const el = (id) => document.getElementById(id);
  const json = async (n) => { const r = await fetch(`dados/${n}.json`); if (!r.ok) throw new Error(n); return r.json(); };
  const iniciar = (f) => f().catch((e) => { console.error(e); el("demo").innerHTML = `<div class="erro">Não consegui carregar os dados. Se você abriu o arquivo direto do computador, rode <code>python -m http.server</code> na raiz do repositório e acesse <code>localhost:8000</code>.</div>`; });
  const data = (iso) => iso.split("-").reverse().join("/");

  // Mesma busca de projetos/documentos/assistente.py, refeita em JavaScript para rodar no navegador.
  const normalizar = (t) => t.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/[^a-z0-9]+/g, " ").trim();
  function busca(trechos, vazias, k = 1.4, b = .6) {
    const fora = new Set(vazias), termos = (t) => normalizar(t).split(" ").filter((p) => p.length > 1 && !fora.has(p)).map((p) => p.slice(0, 5));
    const freq = trechos.map((t) => { const m = new Map(); termos(`${t.documento} ${t.titulo} ${t.titulo} ${t.texto}`).forEach((p) => m.set(p, (m.get(p) ?? 0) + 1)); return m; });
    const tam = freq.map((f) => [...f.values()].reduce((a, c) => a + c, 0)), media = tam.reduce((a, c) => a + c, 0) / trechos.length;
    const raro = (p) => { const n = freq.filter((f) => f.has(p)).length; return Math.log(1 + (trechos.length - n + .5) / (n + .5)); };
    return (pergunta) => { const ps = [...new Set(termos(pergunta))], total = ps.reduce((a, p) => a + raro(p), 0) || 1;
      return trechos.map((t, i) => { const c = k * (1 - b + b * tam[i] / media), tem = ps.filter((p) => freq[i].has(p));
        return { t, pontos: tem.reduce((a, p) => a + raro(p) * freq[i].get(p) * (k + 1) / (freq[i].get(p) + c), 0), cobertura: tem.reduce((a, p) => a + raro(p), 0) / total, tem }; })
        .sort((x, y) => y.pontos - x.pontos).slice(0, 3); };
  }

  // Sorteia semanas do histórico até esvaziar a fila.
  function simular(vazao, fila, vezes = 5000, semente = 1) {
    let s = semente >>> 0; const rnd = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const r = new Array(vezes); for (let i = 0; i < vezes; i++) { let f = 0, n = 0; while (f < fila) { f += vazao[rnd() * vazao.length | 0]; n++; } r[i] = n; }
    return r.sort((a, b) => a - b);
  }
  return { esc, el, json, iniciar, data, normalizar, busca, simular };
})();
if (typeof module !== "undefined") module.exports = IA;
