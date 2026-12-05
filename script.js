
const CHAVE_STORAGE = "contatosUteis";


const TERMOS_BLOQUEADOS = [

  "porra", "caralho", "carai", "merda", "bosta",
  "bostinha", "cacete", "desgraca", "desgracado",
  "desgracada", "inferno","puta", "putaria", "puto", "putinha",
  "foda", "foder", "fodido", "fodida",
  "fudido", "fudida", "fodase", "foda se",
  "buceta", "piroca", "rola", "pau",
  "cu", "cuzao", "cuzona", "caralhada",
  "fdp", "filho da puta", "filha da puta",
  "arrombado", "arrombada", "babaca",
  "idiota", "imbecil", "otario", "otaria",
  "vagabundo", "vagabunda", "canalha",
  "desgraçado", "desgraçada", "retardado",
  "retardada", "escroto", "escrota",
  "lixo humano","viado", "bicha", "preto", "nigger"
];

function normalizarTexto(texto) {
  return texto
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}

function contemTermoBloqueado(texto) {
  const textoNormalizado = ` ${normalizarTexto(texto)} `;

  return TERMOS_BLOQUEADOS.some(termo => {
    const termoNormalizado = normalizarTexto(termo);
    return textoNormalizado.includes(` ${termoNormalizado} `);
  });
}

const NUMEROS_CURTOS = ["100", "180", "181", "188", "190", "191", "192", "193", "194", "197", "198", "199"];
const SUBSTITUICOES_LEET = { "0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "@": "a", "$": "s" };


let contatos = {};
let chaveEmEdicao = null;


const $ = (id) => document.getElementById(id);
const semAcento = (t) => t.normalize("NFD").replace(/[\u0300-\u036f]/g, "");
const gerarChave = (nome) => nome.trim().toLowerCase();

function contemTermoInadequado(nome) {
  const base = semAcento(nome.toLowerCase());
  const leet = base.replace(/[01345@$]/g, (c) => SUBSTITUICOES_LEET[c]);
  return [base, leet].some((texto) =>
    texto.split(/[^a-z0-9]+/).filter(Boolean).some((p) => TERMOS_BLOQUEADOS.includes(p)));
}

function validarNome(nome) {
  const n = nome.trim();
  if (!n) return "Informe o nome do serviço ou da pessoa.";
  if (n.length < 2) return "O nome deve ter pelo menos 2 caracteres.";
  if (contemTermoInadequado(n)) return "Este nome contém um termo inadequado. Use um nome que identifique o serviço ou a pessoa.";
  return "";
}


function validarTelefone(valor) {
  let d = valor.replace(/\D/g, "");
  if (!d) return { erro: "Informe o telefone." };
  if (NUMEROS_CURTOS.includes(d)) return { erro: "", formatado: d };  
  if ((d.length === 12 || d.length === 13) && d.startsWith("55")) d = d.slice(2); 
  if ((d.length !== 10 && d.length !== 11) || !/^[1-9][1-9]/.test(d))
    return { erro: "Telefone inválido. Use DDD + número, por exemplo (41) 99999-9999." };
  const parte = d.length === 11 ? 7 : 6;
  return { erro: "", formatado: `(${d.slice(0, 2)}) ${d.slice(2, parte)}-${d.slice(parte)}` };
}


function carregar() {
  try {
    const salvo = localStorage.getItem(CHAVE_STORAGE);
    if (salvo) contatos = JSON.parse(salvo) || {};
  } catch (e) { contatos = {}; }
}
function formatarTelefoneDigitando() {
  const campo = $("telefone");
  let numeros = campo.value.replace(/\D/g, "");

  if ((numeros.length === 12 || numeros.length === 13) &&
      numeros.startsWith("55")) {
    numeros = numeros.slice(2);
  }

  numeros = numeros.slice(0, 11);

  if (NUMEROS_CURTOS.includes(numeros)) {
    campo.value = numeros;
    return;
  }

  if (numeros.length <= 2) {
    campo.value = numeros;
  } else {
    const ddd = numeros.slice(0, 2);
    const restante = numeros.slice(2);

    if (restante.length <= 4) {
      campo.value = `(${ddd}) ${restante}`;
    } else {
      const limite = numeros.length === 11 ? 7 : 6;
      campo.value =
        `(${ddd}) ${restante.slice(0, limite - 2)}-${restante.slice(limite - 2)}`;
    }
  }
}
function persistir() {
  try { localStorage.setItem(CHAVE_STORAGE, JSON.stringify(contatos)); return true; }
  catch (e) { mostrarStatus("Não foi possível salvar neste navegador.", true); return false; }
}


function mostrarStatus(texto, erro = false) {
  const s = $("status"); s.textContent = texto; s.className = erro ? "erro-geral" : "";
}
function limparErros() {
  $("erro-nome").textContent = ""; $("erro-tel").textContent = "";
  $("nome").classList.remove("invalido"); $("telefone").classList.remove("invalido");
}
function resetarFormulario() {
  chaveEmEdicao = null; $("formulario").reset(); limparErros();
  $("titulo-form").textContent = "Novo contato";
  $("dica-form").textContent = "Preencha os campos marcados com * e clique em Salvar.";
  $("salvar").textContent = "Salvar"; $("cancelar").hidden = true;
}

function mostrar() {
  const filtro = semAcento($("busca").value.trim().toLowerCase());
  const lista = $("lista"); lista.innerHTML = "";
  const chaves = Object.keys(contatos).sort((a, b) => contatos[a].nome.localeCompare(contatos[b].nome, "pt-BR"));
  const visiveis = chaves.filter((k) => semAcento(contatos[k].nome.toLowerCase()).includes(filtro));
  $("contador").textContent = chaves.length === 1 ? "1 contato" : chaves.length + " contatos";

  if (!visiveis.length) {
    const p = document.createElement("li"); p.className = "vazio";
    p.textContent = chaves.length ? "Nenhum contato encontrado para essa busca." : "Nenhum contato cadastrado ainda.";
    lista.appendChild(p); return;
  }
  visiveis.forEach((k) => {
    const c = contatos[k];
    const li = document.createElement("li"); li.className = "contato" + (k === chaveEmEdicao ? " editando" : "");
    const info = document.createElement("div"); info.className = "info";
    const nome = document.createElement("span"); nome.className = "nome"; nome.textContent = c.nome;
    const badge = document.createElement("span"); badge.className = "badge"; badge.textContent = c.categoria;
    const tel = document.createElement("div"); tel.className = "tel"; tel.textContent = c.telefone;
    const topo = document.createElement("div"); topo.append(nome, badge);
    info.append(topo, tel);
    const botoes = document.createElement("div"); botoes.className = "botoes";
    const editar = document.createElement("button"); editar.type = "button"; editar.className = "pequeno"; editar.textContent = "Editar";
    editar.onclick = () => iniciarEdicao(k);
    const excluir = document.createElement("button"); excluir.type = "button"; excluir.className = "pequeno perigo"; excluir.textContent = "Excluir";
    excluir.onclick = () => excluirContato(k);
    botoes.append(editar, excluir);
    li.append(info, botoes); lista.appendChild(li);
  });
}

function iniciarEdicao(chave) {
  const c = contatos[chave]; if (!c) return;
  chaveEmEdicao = chave; limparErros(); mostrarStatus("");
  $("nome").value = c.nome; $("categoria").value = c.categoria; $("telefone").value = c.telefone;
  $("titulo-form").textContent = "Editar contato";
  $("dica-form").textContent = "Altere os dados e clique em Salvar alterações, ou em Cancelar edição.";
  $("salvar").textContent = "Salvar alterações"; $("cancelar").hidden = false;
  mostrar(); $("formulario").scrollIntoView({ behavior: "smooth", block: "start" }); $("nome").focus();
}

function excluirContato(chave) {
  const c = contatos[chave]; if (!c) return;
  if (!window.confirm('Excluir o contato "' + c.nome + '"?')) return;
  delete contatos[chave];
  if (chave === chaveEmEdicao) resetarFormulario();
  persistir(); mostrar(); mostrarStatus("Contato excluído.");
}

function salvarContato(evento) {
  evento.preventDefault(); limparErros(); mostrarStatus("");
  const nome = $("nome").value.trim(), categoria = $("categoria").value;
  const erroNome = validarNome(nome);
  const tel = validarTelefone($("telefone").value);
  if (erroNome) { $("erro-nome").textContent = erroNome; $("nome").classList.add("invalido"); }
  if (tel.erro) { $("erro-tel").textContent = tel.erro; $("telefone").classList.add("invalido"); }
  if (erroNome || tel.erro) { (erroNome ? $("nome") : $("telefone")).focus(); return; }

  const chave = gerarChave(nome);
  if (chave !== chaveEmEdicao && contatos[chave]) {
    $("erro-nome").textContent = "Já existe um contato com esse nome. Use Editar para alterá-lo.";
    $("nome").classList.add("invalido"); $("nome").focus(); return;
  }
  const edicao = chaveEmEdicao !== null;
  if (edicao && chave !== chaveEmEdicao) delete contatos[chaveEmEdicao]; // nome mudou: troca a chave
  contatos[chave] = { nome, categoria, telefone: tel.formatado };
  if (!persistir()) return;
  resetarFormulario(); mostrar();
  mostrarStatus(edicao ? "Contato atualizado." : "Contato salvo.");
}

$("formulario").addEventListener("submit", salvarContato);
$("cancelar").addEventListener("click", () => { resetarFormulario(); mostrar(); mostrarStatus("Edição cancelada."); });
$("busca").addEventListener("input", mostrar);
$("telefone").addEventListener("input", formatarTelefoneDigitando);

carregar();
mostrar();
