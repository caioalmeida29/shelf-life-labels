/* motor.js: as mesmas regras do motor Python (src/etiquetas), sem DOM.
   Validade, encaixe na etiqueta e faixas do painel. Datas em ISO AAAA-MM-DD. */
(function (g) {
  "use strict";

  // ---------- datas ----------
  function somarDias(iso, dias) {
    const [a, m, d] = iso.split("-").map(Number);
    const dt = new Date(Date.UTC(a, m - 1, d));
    dt.setUTCDate(dt.getUTCDate() + dias);
    return dt.toISOString().slice(0, 10);
  }
  function diffDias(isoA, isoB) {
    const p = (s) => { const [a, m, d] = s.split("-").map(Number); return Date.UTC(a, m - 1, d); };
    return Math.round((p(isoA) - p(isoB)) / 86400000);
  }
  function br(iso) {
    if (!iso) return "";
    const [a, m, d] = iso.split("-");
    return `${d}/${m}/${a}`;
  }

  // ---------- validade ----------
  function modoDe(item, nome) {
    return item.modos.find((m) => m.modo === nome) || null;
  }

  /* Devolve {ok:true, vencimento, dias, limitado} ou {ok:false, erro}. */
  function calcular(item, modo, manipulacao, hoje, descongelamento) {
    const regra = modoDe(item, modo);
    if (!regra) return { ok: false, erro: `${item.nome} não tem validade cadastrada para ${modo}.` };
    if (!manipulacao) return { ok: false, erro: "Informe a data de manipulação." };
    if (hoje && manipulacao > hoje) return { ok: false, erro: "A data de manipulação está no futuro." };

    let venc, dias = regra.dias, limitado = false;
    if (modo !== "Descongelado") {
      venc = somarDias(manipulacao, regra.dias);
    } else {
      const cong = modoDe(item, "Congelado");
      if (!cong) return { ok: false, erro: "Item sem modo Congelado: não há o que descongelar." };
      if (!descongelamento) return { ok: false, erro: "Informe quando o item saiu do freezer." };
      if (descongelamento < manipulacao) return { ok: false, erro: "O descongelamento não pode ser antes da manipulação." };
      if (hoje && descongelamento > hoje) return { ok: false, erro: "A data de descongelamento está no futuro." };
      const teto = somarDias(manipulacao, cong.dias);
      if (descongelamento > teto) {
        return { ok: false, erro: `O item já estava vencido no freezer (venceu em ${br(teto)}). Descarte, não descongele.` };
      }
      venc = somarDias(descongelamento, regra.dias);
      if (venc > teto) { venc = teto; dias = diffDias(teto, descongelamento); limitado = true; }
    }
    if (hoje && venc < hoje) return { ok: false, erro: `A etiqueta já nasceria vencida (venceu em ${br(venc)}).` };
    return { ok: true, vencimento: venc, dias, limitado };
  }

  // ---------- encaixe ----------
  const TAMANHOS = {
    "60x60": { largura: 56, altura: 56, maxLinhasNome: 3 },
    "60x50": { largura: 56, altura: 46, maxLinhasNome: 2 },
  };
  const FONTES_NOME = [6.0, 5.2, 4.5, 3.8, 3.2];
  const ALTURA_LINHA = 1.18, LARGURA_CHAR = 0.68;
  const FONTE_TEXTO = 2.6, ALTURA_CABECALHO = 3.6, ALTURA_VENC = 5.4, LINHAS_NUCLEO = 3;
  const ORDEM_SACRIFICIO = ["categoria", "codigo", "temperatura"];

  function quebrar(texto, largura, fonte) {
    const max = Math.floor(largura / (fonte * LARGURA_CHAR));
    const linhas = [];
    let atual = "";
    for (const p of texto.split(/\s+/).filter(Boolean)) {
      if (p.length > max) return null;
      const cand = (atual + " " + p).trim();
      if (cand.length <= max) atual = cand;
      else { linhas.push(atual); atual = p; }
    }
    if (atual) linhas.push(atual);
    return linhas;
  }

  function linhasAlergenos(alergenos, largura) {
    if (!alergenos.length) return 0;
    const l = quebrar(textoAlergenos(alergenos), largura, FONTE_TEXTO);
    return l ? l.length : 99;
  }
  function textoAlergenos(alergenos) {
    return "ALÉRGICOS: CONTÉM " + alergenos.map((a) => a.toUpperCase()).join(", ");
  }

  function ajustar(nome, alergenos, tamanho) {
    const dim = TAMANHOS[tamanho];
    const n = String(nome || "").split(/\s+/).filter(Boolean).join(" ").toUpperCase();
    const linha = FONTE_TEXTO * ALTURA_LINHA;
    const nucleo = ALTURA_CABECALHO + ALTURA_VENC + LINHAS_NUCLEO * linha + linhasAlergenos(alergenos, dim.largura) * linha;
    for (let k = 0; k <= ORDEM_SACRIFICIO.length; k++) {
      const removidos = ORDEM_SACRIFICIO.slice(0, k);
      const mantidos = ORDEM_SACRIFICIO.filter((e) => !removidos.includes(e));
      for (const fonte of FONTES_NOME) {
        const linhas = quebrar(n, dim.largura, fonte);
        if (!linhas || linhas.length > dim.maxLinhasNome) continue;
        const altura = nucleo + linhas.length * fonte * ALTURA_LINHA + mantidos.length * linha;
        if (altura <= dim.altura) {
          const status = fonte === FONTES_NOME[0] && !removidos.length ? "ok" : "ajustado";
          return { status, fonte, linhas, mantidos, removidos };
        }
      }
    }
    // Não coube: devolve o nome quebrado na menor fonte (a prévia mostra o que
    // entra e o que sobra) e o aviso diz o porquê em número.
    const piso = FONTES_NOME[FONTES_NOME.length - 1];
    const quebradas = quebrar(n, dim.largura, piso);
    const motivo = quebradas
      ? `precisa de ${quebradas.length} linhas mesmo com a menor fonte legível, e esta etiqueta comporta ${dim.maxLinhasNome} para o VENC ficar à vista`
      : "tem uma palavra que não cabe numa linha nem com a menor fonte legível";
    return {
      status: "nao_cabe", fonte: piso, linhas: quebradas || [], maxLinhas: dim.maxLinhasNome, mantidos: [],
      removidos: ORDEM_SACRIFICIO.slice(),
      aviso: `O nome não cabe na etiqueta ${tamanho}: ${motivo}. Cadastre um nome mais curto ou use a etiqueta maior.`,
    };
  }

  // ---------- painel ----------
  const HORIZONTE = 3;
  function faixa(venc, hoje) {
    if (venc < hoje) return "vencido";
    if (venc === hoje) return "hoje";
    if (venc <= somarDias(hoje, HORIZONTE)) return "proximos";
    return "ok";
  }
  function classificar(etiquetas, hoje, loja) {
    const b = { vencido: [], hoje: [], proximos: [] };
    etiquetas.forEach((e) => {
      if (e.baixa || (loja && e.loja !== loja)) return;
      const f = faixa(e.vencimento, hoje);
      if (b[f]) b[f].push(e);
    });
    const ord = (x, y) => (x.vencimento + x.manipulacao + x.id < y.vencimento + y.manipulacao + y.id ? -1 : 1);
    Object.values(b).forEach((l) => l.sort(ord));
    return b;
  }

  g.Motor = { somarDias, diffDias, br, modoDe, calcular, ajustar, textoAlergenos, faixa, classificar,
    TAMANHOS, FONTES_NOME, ORDEM_SACRIFICIO, HORIZONTE };
})(window);
