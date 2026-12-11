/* app.js: telas da demonstração. Regras ficam no motor.js; aqui é só interface e estado. */
(function () {
  "use strict";

  const M = window.Motor;
  const D = window.DEMO;
  const CHAVE = "etiquetas-validade-demo-v1";
  const $ = (id) => document.getElementById(id);

  // "hoje" pode ser fixado por ?hoje=AAAA-MM-DD (útil para prints e testes)
  const HOJE = (function () {
    const p = new URLSearchParams(location.search).get("hoje");
    if (p && /^\d{4}-\d{2}-\d{2}$/.test(p)) return p;
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  })();

  const itemPorId = Object.fromEntries(D.itens.map((i) => [i.id, i]));
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  // ---------- estado ----------
  function estadoInicial() {
    const desloc = (n) => (n == null ? null : M.somarDias(HOJE, n));
    const etiquetas = D.etiquetas.map((e) => {
      const item = itemPorId[e.itemId];
      const manip = desloc(e.manipulacao);
      const desc = desloc(e.descongelamento);
      const calc = M.calcular(item, e.modo, manip, null, desc);
      return {
        id: e.id, itemId: e.itemId, loja: e.loja, modo: e.modo, manipulacao: manip, descongelamento: desc,
        vencimento: calc.vencimento, resp: e.resp, criadoEm: manip,
        baixa: e.baixa ? { motivo: e.baixa.motivo, em: desloc(e.baixa.em) } : null,
      };
    });
    return { hoje: HOJE, loja: D.lojas[0], etiquetas, seq: 100 };
  }

  function carregar() {
    try {
      const s = JSON.parse(localStorage.getItem(CHAVE) || "null");
      if (s && s.hoje === HOJE && Array.isArray(s.etiquetas)) return s;
    } catch (e) { /* sem armazenamento: segue com o exemplo */ }
    return estadoInicial();
  }
  function salvar() {
    try { localStorage.setItem(CHAVE, JSON.stringify(estado)); } catch (e) { /* ok */ }
  }

  let estado = carregar();
  const form = { itemId: "102", modo: "Refrigerado", tamanho: "60x60" };

  // ---------- topo e abas ----------
  $("sub-restaurante").textContent = `${D.restaurante} · hoje ${M.br(HOJE)}`;
  $("loja").innerHTML = D.lojas.map((l) => `<option>${esc(l)}</option>`).join("");
  $("loja").value = estado.loja;
  $("loja").addEventListener("change", (ev) => { estado.loja = ev.target.value; salvar(); renderTudo(); });

  document.querySelectorAll(".aba").forEach((b) => b.addEventListener("click", () => irPara(b.dataset.aba)));
  function irPara(aba) {
    document.querySelectorAll(".aba").forEach((b) => b.classList.toggle("ativa", b.dataset.aba === aba));
    document.querySelectorAll(".tela").forEach((t) => t.classList.toggle("ativa", t.id === "tela-" + aba));
  }

  // ---------- formulário ----------
  const categorias = [...new Set(D.itens.map((i) => i.categoria))].sort((a, b) => a.localeCompare(b, "pt-BR"));
  $("item").innerHTML = categorias.map((c) =>
    `<optgroup label="${esc(c)}">` +
    D.itens.filter((i) => i.categoria === c).map((i) => `<option value="${i.id}">${esc(i.nome)}</option>`).join("") +
    "</optgroup>").join("");
  $("resp").innerHTML = D.responsaveis.map((r) => `<option>${esc(r)}</option>`).join("");
  $("manipulacao").value = HOJE;
  $("manipulacao").max = HOJE;
  $("descongelamento").value = HOJE;
  $("descongelamento").max = HOJE;

  $("item").addEventListener("change", (ev) => {
    form.itemId = ev.target.value;
    const item = itemPorId[form.itemId];
    if (!M.modoDe(item, form.modo)) form.modo = item.modos[0].modo;
    renderForm();
  });
  ["manipulacao", "descongelamento", "resp", "copias"].forEach((id) => $(id).addEventListener("input", renderPrevia));
  $("tamanhos").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-tamanho]");
    if (!b) return;
    form.tamanho = b.dataset.tamanho;
    renderForm();
  });
  $("modos").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-modo]");
    if (!b) return;
    form.modo = b.dataset.modo;
    renderForm();
  });

  document.querySelectorAll("[data-exemplo]").forEach((b) => b.addEventListener("click", () => {
    const ex = b.dataset.exemplo;
    if (ex === "longo") Object.assign(form, { itemId: "110", modo: "Refrigerado", tamanho: "60x60" });
    if (ex === "naocabe") Object.assign(form, { itemId: "115", modo: "Refrigerado", tamanho: "60x50" });
    if (ex === "descongelado") {
      Object.assign(form, { itemId: "101", modo: "Descongelado", tamanho: "60x60" });
      $("manipulacao").value = M.somarDias(HOJE, -30);
      $("descongelamento").value = M.somarDias(HOJE, -1);
    } else {
      $("manipulacao").value = HOJE;
    }
    renderForm();
  }));

  function lerPedido() {
    const item = itemPorId[form.itemId];
    const manip = $("manipulacao").value;
    const desc = form.modo === "Descongelado" ? $("descongelamento").value : null;
    const calc = M.calcular(item, form.modo, manip, HOJE, desc);
    const enc = M.ajustar(item.nome, item.alergenos, form.tamanho);
    const copias = Math.min(10, Math.max(1, parseInt($("copias").value, 10) || 1));
    return { item, manip, desc, calc, enc, copias, resp: $("resp").value };
  }

  function renderForm() {
    const item = itemPorId[form.itemId];
    $("item").value = form.itemId;
    $("modos").innerHTML = item.modos.map((m) =>
      `<button type="button" class="chip ${m.modo === form.modo ? "ativo" : ""}" data-modo="${m.modo}" role="radio" aria-checked="${m.modo === form.modo}">` +
      `${m.modo} <small>${m.dias} ${m.dias === 1 ? "dia" : "dias"}</small></button>`).join("");
    document.querySelectorAll("[data-tamanho]").forEach((b) => b.classList.toggle("ativo", b.dataset.tamanho === form.tamanho));
    $("campo-descong").hidden = form.modo !== "Descongelado";
    renderPrevia();
  }

  function htmlEtiqueta(p, loja) {
    const { item, calc, enc } = p;
    const regra = M.modoDe(item, form.modo);
    const curta = (iso) => (iso ? M.br(iso).slice(0, 6) + iso.slice(2, 4) : "");
    const dias = calc.ok ? `${calc.dias} ${calc.dias === 1 ? "dia" : "dias"}` : "?";
    // Não cabe: mostra o nome na menor fonte; o que passa do limite de linhas
    // aparece riscado, para a prévia mostrar o porquê em vez de só dizer.
    const linhasNome = enc.status === "nao_cabe" && !enc.linhas.length ? [item.nome.toUpperCase()] : enc.linhas;
    const sobra = (i) => enc.status === "nao_cabe" && (!enc.linhas.length || i >= enc.maxLinhas);
    const tem = (x) => enc.mantidos.includes(x);
    return `
      <div class="etq-topo"><span>${esc(loja)}</span><span>1 ${esc(item.unidade)}</span></div>
      <div class="etq-nome" style="font-size:${enc.fonte}mm">${linhasNome.map((l, i) =>
        sobra(i) ? `<div class="etq-sobra" title="Linha que não entra nesta etiqueta">${esc(l)}</div>` : `<div>${esc(l)}</div>`).join("")}</div>
      <div class="etq-l"><b>${esc(form.modo.toUpperCase())}</b> · Validade: ${dias}</div>
      <div class="etq-l">Manip.: ${curta(p.manip)}${p.desc ? ` · Descong.: ${curta(p.desc)}` : ""}</div>
      <div class="etq-venc">VENC: ${calc.ok ? M.br(calc.vencimento) : "--/--/----"}</div>
      ${item.alergenos.length ? `<div class="etq-l etq-alerg">${esc(M.textoAlergenos(item.alergenos))}</div>` : ""}
      ${tem("temperatura") && regra && regra.temp ? `<div class="etq-l">Temp.: ${esc(regra.temp)}</div>` : ""}
      ${tem("codigo") ? `<div class="etq-l">Cód.: ${esc(item.id)}</div>` : ""}
      ${tem("categoria") ? `<div class="etq-l">Categoria: ${esc(item.categoria)}</div>` : ""}
      <div class="etq-l">Resp.: ${esc(p.resp)}</div>`;
  }

  function renderPrevia() {
    const p = lerPedido();
    const etq = $("etiqueta");
    etq.className = "etiqueta tam-" + form.tamanho + (p.enc.status === "nao_cabe" ? " estourada" : "");
    etq.innerHTML = htmlEtiqueta(p, estado.loja);

    const st = $("status-encaixe");
    const aviso = $("aviso-encaixe");
    const rotulos = { ok: "Cabe inteira", ajustado: "Ajustada para caber", nao_cabe: "Não cabe" };
    st.textContent = rotulos[p.enc.status];
    st.className = "status-encaixe " + p.enc.status;
    aviso.hidden = p.enc.status === "ok";
    if (p.enc.status === "ajustado") {
      const partes = [];
      if (p.enc.fonte < M.FONTES_NOME[0]) partes.push(`nome reduzido para ${String(p.enc.fonte).replace(".", ",")} mm`);
      if (p.enc.removidos.length) partes.push("sem " + p.enc.removidos.map((r) => ({ categoria: "categoria", codigo: "código", temperatura: "temperatura" }[r])).join(", "));
      aviso.className = "aviso info";
      aviso.textContent = `Ajuste automático: ${partes.join("; ")}. Nome, validade, VENC e alérgenos nunca saem.`;
    } else if (p.enc.status === "nao_cabe") {
      aviso.className = "aviso erro";
      aviso.textContent = p.enc.aviso;
    }

    const c = $("calculo");
    if (!p.calc.ok) {
      c.className = "calculo erro";
      c.innerHTML = `<b>Não dá para imprimir.</b> ${esc(p.calc.erro)}`;
    } else {
      const f = M.faixa(p.calc.vencimento, HOJE);
      const quando = f === "hoje" ? "vence hoje" : `vence em ${M.diffDias(p.calc.vencimento, HOJE)} ${M.diffDias(p.calc.vencimento, HOJE) === 1 ? "dia" : "dias"}`;
      c.className = "calculo ok";
      c.innerHTML = `Vencimento <b>${M.br(p.calc.vencimento)}</b> (${quando})` +
        (p.calc.limitado ? `<span class="nota">Limitado pelo vencimento original do item congelado: descongelar não renova a validade.</span>` : "");
    }
    $("btn-imprimir").disabled = !p.calc.ok || p.enc.status === "nao_cabe";
    $("btn-imprimir").textContent = p.copias > 1 ? `Imprimir ${p.copias} etiquetas` : "Imprimir etiqueta";
  }

  $("btn-imprimir").addEventListener("click", () => {
    const p = lerPedido();
    if (!p.calc.ok || p.enc.status === "nao_cabe") return;
    const novas = [];
    for (let i = 0; i < p.copias; i++) {
      estado.seq += 1;
      novas.push({
        id: "N" + estado.seq, itemId: p.item.id, loja: estado.loja, modo: form.modo, manipulacao: p.manip,
        descongelamento: p.desc, vencimento: p.calc.vencimento, resp: p.resp, criadoEm: HOJE, baixa: null,
      });
    }
    estado.etiquetas.push(...novas);
    salvar();
    imprimir(p);
    renderPainel();
    toast(`${p.copias > 1 ? p.copias + " etiquetas registradas" : "Etiqueta registrada"} no painel de vencimentos.`, () => {
      const ids = new Set(novas.map((n) => n.id));
      estado.etiquetas = estado.etiquetas.filter((e) => !ids.has(e.id));
      salvar();
      renderPainel();
    });
  });

  function imprimir(p) {
    const [w, h] = form.tamanho.split("x");
    $("estilo-pagina").textContent = `@page { size: ${w}mm ${h}mm; margin: 0; }`;
    const area = $("area-impressao");
    area.innerHTML = Array.from({ length: p.copias }, () =>
      `<div class="etiqueta tam-${form.tamanho}">${htmlEtiqueta(p, estado.loja)}</div>`).join("");
    try { window.print(); } catch (e) { /* navegador sem impressão: o registro já foi feito */ }
  }

  // ---------- painel de vencimentos ----------
  const TITULOS = {
    vencido: ["Vencidos", "Tirar da cozinha agora"],
    hoje: ["Vencem hoje", "Usar primeiro ou descartar no fim do turno"],
    proximos: [`Próximos ${M.HORIZONTE} dias`, "Planejar o uso"],
  };

  function relativo(venc) {
    const d = M.diffDias(venc, HOJE);
    if (d < 0) return `venceu há ${-d} ${d === -1 ? "dia" : "dias"}`;
    if (d === 0) return "vence hoje";
    return `vence em ${d} ${d === 1 ? "dia" : "dias"}`;
  }

  function renderPainel() {
    const b = M.classificar(estado.etiquetas, HOJE, estado.loja);
    const total = b.vencido.length + b.hoje.length;
    $("contador-aba").textContent = total || "";
    $("contador-aba").className = "contador" + (b.vencido.length ? " alerta" : "");

    const daLoja = estado.etiquetas.filter((e) => e.loja === estado.loja && e.baixa);
    const perdas = daLoja.filter((e) => e.baixa.motivo === "perda").length;
    $("resumo").innerHTML = ["vencido", "hoje", "proximos"].map((f) =>
      `<a class="numero ${f}" href="#faixa-${f}"><b>${b[f].length}</b><span>${TITULOS[f][0]}</span></a>`).join("") +
      `<div class="numero perda"><b>${perdas}</b><span>Perdas registradas</span></div>`;

    $("listas").innerHTML = ["vencido", "hoje", "proximos"].map((f) => {
      const lista = b[f];
      const corpo = lista.length ? lista.map((e) => {
        const item = itemPorId[e.itemId];
        return `<li class="cartao-venc ${f}">
          <div class="venc-info">
            <div class="venc-nome">${esc(item.nome)}</div>
            <div class="venc-meta">${esc(e.modo)} · manip. ${M.br(e.manipulacao)}${e.descongelamento ? ` · descong. ${M.br(e.descongelamento)}` : ""} · ${esc(e.resp)}</div>
          </div>
          <div class="venc-data"><b>${M.br(e.vencimento)}</b><span>${relativo(e.vencimento)}</span></div>
          <div class="venc-acoes">
            <button type="button" class="btn-baixa" data-baixa="usado" data-id="${e.id}">Usado</button>
            <button type="button" class="btn-baixa perda" data-baixa="perda" data-id="${e.id}">Perda</button>
          </div>
        </li>`;
      }).join("") : `<li class="vazio">Nada aqui. Boa.</li>`;
      return `<section class="faixa" id="faixa-${f}">
        <h3>${TITULOS[f][0]} <small>${TITULOS[f][1]}</small></h3>
        <ul class="lista-venc">${corpo}</ul></section>`;
    }).join("");

    const recentes = daLoja.slice().sort((x, y) => (x.baixa.em < y.baixa.em ? 1 : -1)).slice(0, 6);
    $("lista-baixas").innerHTML = recentes.length ? recentes.map((e) =>
      `<li><span><b>${esc(itemPorId[e.itemId].nome)}</b> · ${e.baixa.motivo === "perda" ? "perda" : "usado"} em ${M.br(e.baixa.em)}</span>
       <button type="button" class="link" data-desfazer="${e.id}">Desfazer</button></li>`).join("")
      : `<li class="vazio">Nenhuma baixa nesta unidade.</li>`;
  }

  $("listas").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-baixa]");
    if (!b) return;
    const e = estado.etiquetas.find((x) => x.id === b.dataset.id);
    if (!e || e.baixa) return;
    e.baixa = { motivo: b.dataset.baixa, em: HOJE };
    salvar();
    renderPainel();
    toast(`${itemPorId[e.itemId].nome}: baixa como ${e.baixa.motivo}.`, () => desfazer(e.id));
  });
  $("lista-baixas").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-desfazer]");
    if (b) desfazer(b.dataset.desfazer);
  });
  function desfazer(id) {
    const e = estado.etiquetas.find((x) => x.id === id);
    if (!e || !e.baixa) return;
    e.baixa = null;
    salvar();
    renderPainel();
  }

  // ---------- catálogo ----------
  function renderCatalogo() {
    const ordem = ["Ambiente", "Refrigerado", "Congelado", "Descongelado"];
    $("tabela-catalogo").innerHTML =
      `<thead><tr><th>Cód.</th><th>Item</th><th>Categoria</th>${ordem.map((o) => `<th class="num">${o}</th>`).join("")}<th>Alérgenos</th></tr></thead><tbody>` +
      D.itens.map((i) => `<tr><td class="cod">${i.id}</td><td>${esc(i.nome)}</td><td>${esc(i.categoria)}</td>` +
        ordem.map((o) => { const m = M.modoDe(i, o); return `<td class="num">${m ? m.dias + "d" : "<span class='traco'>·</span>"}</td>`; }).join("") +
        `<td>${i.alergenos.map(esc).join(", ") || "<span class='traco'>·</span>"}</td></tr>`).join("") + "</tbody>";
  }
  $("btn-restaurar").addEventListener("click", () => {
    estado = estadoInicial();
    salvar();
    $("loja").value = estado.loja;
    renderTudo();
    toast("Dados de exemplo restaurados.");
  });

  // ---------- toast com desfazer ----------
  let timerToast = null, acaoDesfazer = null;
  function toast(texto, desfazerFn) {
    $("toast-texto").textContent = texto;
    acaoDesfazer = desfazerFn || null;
    $("toast-desfazer").hidden = !desfazerFn;
    $("toast").hidden = false;
    clearTimeout(timerToast);
    timerToast = setTimeout(() => { $("toast").hidden = true; acaoDesfazer = null; }, 7000);
  }
  $("toast-desfazer").addEventListener("click", () => {
    if (acaoDesfazer) acaoDesfazer();
    acaoDesfazer = null;
    $("toast").hidden = true;
  });

  function renderTudo() { renderForm(); renderPainel(); renderCatalogo(); }
  renderTudo();
  const abaInicial = new URLSearchParams(location.search).get("aba");
  if (abaInicial) irPara(abaInicial);
})();
