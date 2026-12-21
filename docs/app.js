"use strict";
/* Docs Responde — demo no navegador.
   Mesma lógica do pacote Python: divisão por seção, busca BM25,
   trava anti-alucinação (cobertura mínima) e resposta extrativa com
   citação. Nenhum texto do usuário entra via innerHTML — só textContent. */

const DOCUMENTOS_INICIAIS = [
  {
    nome: "politica-de-ferias.md",
    secoes: [
      ["Direito e período", "Todo colaborador tem direito a 30 dias corridos de férias após completar 12 meses de trabalho. As férias podem ser divididas em até três períodos, desde que um deles tenha no mínimo 14 dias corridos e os demais no mínimo 5 dias corridos cada."],
      ["Como solicitar", "A solicitação de férias deve ser feita no sistema interno com pelo menos 30 dias de antecedência em relação à data de início pretendida. O gestor direto aprova ou propõe nova data em até 5 dias úteis após a solicitação."],
      ["Pagamento e abono", "O pagamento das férias, acrescido do terço constitucional, é feito até 2 dias antes do início do período. O colaborador pode converter até um terço das férias em abono pecuniário, desde que solicite com 15 dias de antecedência do fim do período aquisitivo."],
      ["Férias coletivas", "A empresa pode conceder férias coletivas entre 20 de dezembro e 5 de janeiro, comunicando os colaboradores com pelo menos 45 dias de antecedência."],
    ],
  },
  {
    nome: "politica-de-reembolso.md",
    secoes: [
      ["Despesas reembolsáveis", "São reembolsáveis despesas de transporte, alimentação em viagem a trabalho, hospedagem e materiais de escritório previamente aprovados. Despesas pessoais, multas de trânsito e bebidas alcoólicas não são reembolsáveis em nenhuma hipótese."],
      ["Como pedir reembolso", "O pedido de reembolso é feito no sistema financeiro em até 10 dias corridos após a despesa, anexando a nota fiscal ou o recibo legível. Pedidos sem comprovante são recusados automaticamente pelo sistema."],
      ["Prazos e limites", "O reembolso aprovado é pago em até 7 dias úteis após a aprovação do gestor. O limite de alimentação em viagem é de 120 reais por dia, e o limite de hospedagem é de 450 reais por diária, salvo aprovação prévia da diretoria."],
      ["Viagens", "Viagens a trabalho precisam de aprovação prévia do gestor com pelo menos 7 dias de antecedência. Passagens aéreas são compradas exclusivamente pela área administrativa."],
    ],
  },
  {
    nome: "politica-de-seguranca-da-informacao.md",
    secoes: [
      ["Senhas e acesso", "Toda conta corporativa deve usar senha com no mínimo 14 caracteres e autenticação em dois fatores ativada. Senhas nunca devem ser compartilhadas, anotadas em papel ou reutilizadas de contas pessoais."],
      ["Dados pessoais e LGPD", "Dados pessoais de clientes só podem ser acessados por colaboradores com necessidade comprovada de trabalho. Qualquer suspeita de vazamento de dados deve ser comunicada ao encarregado de dados em até 24 horas após a descoberta."],
      ["Equipamentos e trabalho remoto", "O notebook corporativo deve permanecer com criptografia de disco ativada e bloqueio automático de tela em 5 minutos. É proibido armazenar documentos internos em serviços pessoais de nuvem ou enviar documentos internos para ferramentas externas de inteligência artificial sem aprovação da área de segurança."],
      ["Incidentes", "Incidentes de segurança, como e-mail de phishing clicado ou equipamento perdido, devem ser reportados imediatamente no canal interno de incidentes. Nenhum colaborador será punido por reportar um incidente de boa-fé."],
    ],
  },
];

const SUGESTOES = [
  "Quantos dias de férias eu tenho direito?",
  "Como peço reembolso de uma despesa?",
  "Qual o limite de alimentação em viagem?",
  "Qual o tamanho mínimo da senha corporativa?",
  "Qual é o plano de saúde oferecido pela empresa?",
];

const PARADAS = new Set(("a o e de da do das dos em no na nos nas por pelo pela para com sem que se um uma ao aos é são foi como mais mas ou quando já eu ele ela meu minha seu sua este esta isso esse essa qual quais quem onde posso pode devo deve há sobre entre até após antes também só").split(" "));

function normalizar(texto) {
  return texto.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}
function radical(token) {
  for (const sufixo of ["coes", "cao", "mente", "ando", "endo", "indo", "ados", "adas", "ado", "ada"]) {
    if (token.endsWith(sufixo) && token.length - sufixo.length >= 4) return token.slice(0, -sufixo.length);
  }
  if (token.endsWith("es") && token.length > 5) return token.slice(0, -2);
  if (token.endsWith("s") && token.length > 4) return token.slice(0, -1);
  return token;
}
function tokenizar(texto) {
  const brutos = normalizar(texto).match(/[a-z0-9][a-z0-9-]{1,}/g) || [];
  return brutos.filter((t) => !PARADAS.has(t) && t.length >= 3).map(radical);
}

let trechos = [];
let frequencias = [];
let idf = new Map();
let tamanhoMedio = 1;

function reconstruirIndice() {
  frequencias = trechos.map((t) => {
    const freq = new Map();
    for (const token of tokenizar(t.secao + " " + t.texto)) freq.set(token, (freq.get(token) || 0) + 1);
    return freq;
  });
  const tamanhos = frequencias.map((f) => Math.max([...f.values()].reduce((a, b) => a + b, 0), 1));
  tamanhoMedio = tamanhos.reduce((a, b) => a + b, 0) / Math.max(tamanhos.length, 1);
  idf = new Map();
  for (const freq of frequencias) {
    for (const termo of freq.keys()) idf.set(termo, (idf.get(termo) || 0) + 1);
  }
  for (const [termo, n] of idf) idf.set(termo, Math.log(1 + (trechos.length - n + 0.5) / (n + 0.5)));
  document.getElementById("estado-indice").textContent =
    trechos.length + " trechos indexados · busca local";
}

function buscar(pergunta) {
  const termos = [...new Set(tokenizar(pergunta))];
  const pontuados = [];
  trechos.forEach((trecho, i) => {
    let pontos = 0;
    const encontrados = [];
    const tamanho = Math.max([...frequencias[i].values()].reduce((a, b) => a + b, 0), 1);
    for (const termo of termos) {
      const ocorrencias = frequencias[i].get(termo) || 0;
      if (!ocorrencias) continue;
      encontrados.push(termo);
      pontos += (idf.get(termo) || 0) * (ocorrencias * 2.5) /
        (ocorrencias + 1.5 * (0.25 + 0.75 * tamanho / tamanhoMedio));
    }
    if (pontos > 0) pontuados.push({ trecho, pontos, encontrados });
  });
  pontuados.sort((a, b) => b.pontos - a.pontos);
  const melhor = pontuados.length ? pontuados[0].pontos : 1;
  return pontuados.slice(0, 4).map((r) => ({ ...r, relevancia: r.pontos / melhor, termos }));
}

function elemento(tag, classe, texto) {
  const el = document.createElement(tag);
  if (classe) el.className = classe;
  if (texto !== undefined) el.textContent = texto;
  return el;
}

function renderizarDocumentos(destacados) {
  const caixa = document.getElementById("documentos");
  caixa.replaceChildren();
  const porDocumento = new Map();
  for (const trecho of trechos) {
    if (!porDocumento.has(trecho.documento)) porDocumento.set(trecho.documento, []);
    porDocumento.get(trecho.documento).push(trecho);
  }
  for (const [nome, lista] of porDocumento) {
    const bloco = elemento("div", "documento");
    bloco.appendChild(elemento("h3", "", nome));
    for (const trecho of lista) {
      const div = elemento("div", "trecho" + (destacados.has(trecho.id) ? " destacado" : ""));
      div.id = "trecho-" + trecho.id;
      div.appendChild(elemento("span", "secao", trecho.secao));
      div.appendChild(elemento("p", "", trecho.texto));
      bloco.appendChild(div);
    }
    caixa.appendChild(bloco);
  }
}

function sentencas(texto) {
  return texto.split(/(?<=[.!?])\s+(?=[A-ZÀ-Ú0-9])/).map((s) => s.trim()).filter(Boolean);
}

function responder(pergunta) {
  const caixaResposta = document.getElementById("resposta");
  const listaFontes = document.getElementById("fontes");
  const medidor = document.getElementById("medidor");
  caixaResposta.replaceChildren();
  listaFontes.replaceChildren();
  const resultados = buscar(pergunta);
  const termos = new Set(tokenizar(pergunta));
  const cobertura = resultados.length
    ? resultados[0].encontrados.length / Math.max(termos.size, 1) : 0;

  if (!resultados.length || cobertura < 0.34) {
    caixaResposta.className = "resposta recusa";
    caixaResposta.dataset.estado = "vazio";
    caixaResposta.appendChild(elemento("p", "",
      "Não encontrei essa informação nos documentos indexados. Posso responder apenas " +
      "com base no que está escrito neles — tente reformular a pergunta ou indexe o " +
      "documento que trata do assunto. (É a trava anti-alucinação: sem fonte, sem resposta.)"));
    medidor.hidden = true;
    renderizarDocumentos(new Set());
    return;
  }

  const fontes = resultados.filter((r) => r.relevancia >= 0.35).slice(0, 3);
  caixaResposta.className = "resposta";
  delete caixaResposta.dataset.estado;
  let afirmacoes = 0;
  for (const fonte of fontes) {
    const candidatas = sentencas(fonte.trecho.texto)
      .map((s) => ({ s, acertos: tokenizar(s).filter((t) => termos.has(t)).length }))
      .filter((c) => c.acertos > 0)
      .sort((a, b) => b.acertos - a.acertos)
      .slice(0, 2);
    for (const candidata of candidatas) {
      if (afirmacoes >= 4) break;
      const p = elemento("p");
      p.appendChild(document.createTextNode(candidata.s + " "));
      p.appendChild(elemento("span", "citacao",
        "[" + fonte.trecho.documento + " · " + fonte.trecho.secao + "]"));
      caixaResposta.appendChild(p);
      afirmacoes += 1;
    }
  }
  const confianca = Math.min(1, 0.45 + 0.55 * cobertura);
  medidor.hidden = false;
  document.getElementById("barra-confianca").style.width = Math.round(confianca * 100) + "%";
  document.getElementById("valor-confianca").textContent = Math.round(confianca * 100) + "%";
  for (const fonte of fontes) {
    const li = elemento("li");
    li.appendChild(document.createTextNode(fonte.trecho.documento + " · " + fonte.trecho.secao + " "));
    li.appendChild(elemento("span", "relevancia",
      "(relevância " + Math.round(fonte.relevancia * 100) + "%)"));
    listaFontes.appendChild(li);
  }
  renderizarDocumentos(new Set(fontes.map((f) => f.trecho.id)));
}

function adicionarDocumento(nome, texto) {
  const secoes = [];
  let titulo = "início";
  let paragrafos = [];
  for (const linha of texto.split(/\r?\n/)) {
    const cabecalho = linha.match(/^#{1,6}\s+(.+)$/);
    if (cabecalho) {
      if (paragrafos.length) secoes.push([titulo, paragrafos.join(" ")]);
      titulo = cabecalho[1].trim();
      paragrafos = [];
    } else if (linha.trim()) {
      paragrafos.push(linha.trim());
    }
  }
  if (paragrafos.length) secoes.push([titulo, paragrafos.join(" ")]);
  for (const [secao, conteudo] of secoes) {
    trechos.push({ id: trechos.length, documento: nome, secao, texto: conteudo });
  }
  return secoes.length;
}

function iniciar() {
  for (const documento of DOCUMENTOS_INICIAIS) {
    for (const [secao, texto] of documento.secoes) {
      trechos.push({ id: trechos.length, documento: documento.nome, secao, texto });
    }
  }
  reconstruirIndice();
  renderizarDocumentos(new Set());

  const sugestoes = document.getElementById("sugestoes");
  sugestoes.replaceChildren(); // estado inicial pré-renderizado no HTML (CLS)
  for (const sugestao of SUGESTOES) {
    const botao = elemento("button", "", sugestao);
    botao.type = "button";
    botao.addEventListener("click", () => {
      document.getElementById("pergunta").value = sugestao;
      responder(sugestao);
    });
    sugestoes.appendChild(botao);
  }

  document.getElementById("botao-perguntar").addEventListener("click", () => {
    const pergunta = document.getElementById("pergunta").value.trim();
    if (!pergunta) {
      const caixa = document.getElementById("resposta");
      caixa.replaceChildren();
      caixa.className = "resposta recusa";
      caixa.dataset.estado = "erro";
      caixa.setAttribute("role", "alert");
      caixa.appendChild(elemento("p", "",
        "Erro: escreva uma pergunta antes de perguntar aos documentos. " +
        "Exemplo: Quantos dias de férias eu tenho direito?"));
      document.getElementById("pergunta").focus();
      return;
    }
    responder(pergunta);
  });
  document.getElementById("pergunta").addEventListener("keydown", (evento) => {
    if (evento.key === "Enter" && !evento.shiftKey) {
      evento.preventDefault();
      const pergunta = evento.target.value.trim();
      if (pergunta) responder(pergunta);
    }
  });
  document.getElementById("botao-adicionar").addEventListener("click", () => {
    const nome = document.getElementById("novo-nome").value.trim() || "documento-meu.md";
    const texto = document.getElementById("novo-texto").value.trim();
    if (texto.length > 2000000) {
      document.getElementById("nota-adicionar").textContent =
        "Documento grande demais (máximo 2 MB, igual ao limite da CLI).";
      return;
    }
    const nota = document.getElementById("nota-adicionar");
    if (!texto) {
      nota.textContent = "Cole o texto do documento antes de adicionar.";
      return;
    }
    const secoes = adicionarDocumento(nome, texto);
    reconstruirIndice();
    renderizarDocumentos(new Set());
    nota.textContent = "Documento indexado: " + secoes + " seção(ões) de " + nome + ". Já pode perguntar sobre ele.";
  });
}

iniciar();
document.querySelector('[data-estado="carregando"]')?.remove();
document.querySelector("main")?.removeAttribute("aria-busy");
