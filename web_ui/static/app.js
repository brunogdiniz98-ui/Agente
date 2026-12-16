const formulario = document.getElementById("formulario-chat");
const campoMensagem = document.getElementById("campo-mensagem");
const botaoEnviar = document.getElementById("botao-enviar");
const historico = document.getElementById("historico-mensagens");
const statusConexao = document.getElementById("status-conexao");
const botoesAtalho = document.querySelectorAll(".atalhos__botao");

function criarSessionIdSeguro() {
  try {
    if (globalThis.crypto && typeof globalThis.crypto.randomUUID === "function") {
      return `sessao_${globalThis.crypto.randomUUID().slice(0, 8)}`;
    }
  } catch (_) {
    // Fallback caso crypto.randomUUID não esteja disponível no contexto
  }

  const aleatorio = Math.random().toString(36).slice(2, 10);
  return `sessao_${aleatorio || "padrao"}`;
}

const sessionId = criarSessionIdSeguro();

function atualizarStatus(texto, ocupado = false) {
  try {
    if (!statusConexao) return;

    const indicador = statusConexao.querySelector(".status-conexao__indicador");
    if (indicador) {
      indicador.classList.toggle("status-conexao__indicador--ativo", !ocupado);
      indicador.classList.toggle("status-conexao__indicador--ocupado", ocupado);
    }

    if (statusConexao.lastChild) {
      statusConexao.lastChild.textContent = ` ${texto}`;
    } else {
      statusConexao.appendChild(document.createTextNode(` ${texto}`));
    }
  } catch (erro) {
    console.error("Falha ao atualizar status de conexão:", erro);
  }
}

function adicionarMensagem({ autor, etiqueta, texto, tipo }) {
  try {
    if (!historico) return null;

    const artigo = document.createElement("article");
    artigo.className = `mensagem mensagem--${tipo || "agente"}`;

    const cabecalho = document.createElement("header");
    cabecalho.className = "mensagem__topo";

    const spanAutor = document.createElement("span");
    spanAutor.className = "mensagem__autor";
    spanAutor.textContent = autor || "Sistema";
    cabecalho.appendChild(spanAutor);

    if (etiqueta) {
      const spanEtiqueta = document.createElement("span");
      spanEtiqueta.className = "mensagem__etiqueta";
      spanEtiqueta.textContent = etiqueta;
      cabecalho.appendChild(spanEtiqueta);
    }

    const paragrafo = document.createElement("p");
    paragrafo.className = "mensagem__texto";
    paragrafo.textContent = texto ?? "";

    artigo.append(cabecalho, paragrafo);
    historico.appendChild(artigo);
    historico.scrollTop = historico.scrollHeight;
    return artigo;
  } catch (erro) {
    console.error("Falha ao renderizar mensagem no histórico:", erro);
    return null;
  }
}

function atualizarElementoMensagem(elemento, etiqueta, texto) {
  if (!elemento) {
    adicionarMensagem({
      autor: "copiloto_industrial",
      etiqueta,
      texto,
      tipo: "agente",
    });
    return;
  }

  try {
    const elEtiqueta = elemento.querySelector(".mensagem__etiqueta");
    const elTexto = elemento.querySelector(".mensagem__texto");

    if (elEtiqueta && etiqueta) {
      elEtiqueta.textContent = etiqueta;
    }
    if (elTexto) {
      elTexto.textContent = texto ?? "";
    }

    if (historico) {
      historico.scrollTop = historico.scrollHeight;
    }
  } catch (erro) {
    console.error("Falha ao atualizar mensagem existente:", erro);
  }
}

async function extrairMensagemErroHttp(resposta) {
  let detalhe = `Falha HTTP ${resposta.status}`;
  try {
    const dadosErro = await resposta.json();
    if (dadosErro && typeof dadosErro.detail === "string" && dadosErro.detail.trim()) {
      detalhe = dadosErro.detail.trim();
    }
  } catch (_) {
    try {
      const textoErro = await resposta.text();
      if (textoErro && textoErro.trim()) {
        detalhe = textoErro.trim();
      }
    } catch (__) {
      // Mantém mensagem HTTP padrão
    }
  }
  return detalhe;
}

async function enviarMensagem(texto) {
  let carregando = null;

  try {
    const mensagemLimpa = typeof texto === "string" ? texto.trim() : "";
    if (!mensagemLimpa) {
      atualizarStatus("Digite uma mensagem válida", true);
      return;
    }

    adicionarMensagem({
      autor: "Você",
      etiqueta: "Operador",
      texto: mensagemLimpa,
      tipo: "usuario",
    });

    if (campoMensagem) {
      campoMensagem.value = "";
    }
    if (botaoEnviar) {
      botaoEnviar.disabled = true;
    }
    atualizarStatus("Consultando agentes...", true);

    carregando = adicionarMensagem({
      autor: "copiloto_industrial",
      etiqueta: "Processando",
      texto: "Analisando solicitação e executando ferramentas...",
      tipo: "agente",
    });

    const resposta = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: mensagemLimpa,
        session_id: sessionId,
      }),
    });

    if (!resposta.ok) {
      const detalheErro = await extrairMensagemErroHttp(resposta);
      throw new Error(detalheErro);
    }

    let dados;
    try {
      dados = await resposta.json();
    } catch (erroJson) {
      throw new Error(`Resposta JSON inválida do servidor: ${erroJson.message}`);
    }

    const textoResposta =
      dados && typeof dados.reply === "string" && dados.reply.trim()
        ? dados.reply.trim()
        : "Resposta vazia recebida do agente.";

    atualizarElementoMensagem(carregando, "Resposta", textoResposta);
    atualizarStatus("Pronto na porta 8080", false);
  } catch (erro) {
    const motivo = erro instanceof Error && erro.message ? erro.message : "Erro inesperado.";
    atualizarElementoMensagem(
      carregando,
      "Erro",
      `Não foi possível obter resposta do backend: ${motivo}`
    );
    atualizarStatus("Erro de comunicação", true);
  } finally {
    if (botaoEnviar) {
      botaoEnviar.disabled = false;
    }
    if (campoMensagem) {
      try {
        campoMensagem.focus();
      } catch (_) {
        // Ignora falha de foco caso o elemento não esteja focável
      }
    }
  }
}

if (formulario) {
  formulario.addEventListener("submit", (evento) => {
    try {
      evento.preventDefault();
      enviarMensagem(campoMensagem ? campoMensagem.value : "");
    } catch (erro) {
      console.error("Erro no envio do formulário:", erro);
      atualizarStatus("Erro ao enviar mensagem", true);
    }
  });
}

if (campoMensagem) {
  campoMensagem.addEventListener("keydown", (evento) => {
    try {
      if (evento.key === "Enter" && !evento.shiftKey) {
        evento.preventDefault();
        enviarMensagem(campoMensagem.value);
      }
    } catch (erro) {
      console.error("Erro no atalho Enter:", erro);
    }
  });
}

if (botoesAtalho && botoesAtalho.length > 0) {
  botoesAtalho.forEach((botao) => {
    botao.addEventListener("click", () => {
      try {
        if (campoMensagem) {
          campoMensagem.value = botao.dataset.prompt || "";
          campoMensagem.focus();
        }
      } catch (erro) {
        console.error("Erro ao preencher atalho:", erro);
      }
    });
  });
}