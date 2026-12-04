let contatos = {};
const CHAVE_STORAGE = "contatosUteis";

function gerarChave(nome) {
  return nome.trim().toLowerCase();
}

function carregar() {
  try {
    const salvo = localStorage.getItem(CHAVE_STORAGE);
    if (salvo) contatos = JSON.parse(salvo);
  } catch (e) { contatos = {}; }
}

function persistir() {
  try { localStorage.setItem(CHAVE_STORAGE, JSON.stringify(contatos)); } catch (e) {}
}

function inserirOuAtualizar(nome, categoria, telefone) {
  contatos[gerarChave(nome)] = { nome: nome.trim(), categoria, telefone: telefone.trim() };
  persistir();
}

function excluir(chave) {
  delete contatos[chave];
  persistir();
  mostrar();
}

function mostrar() {
  const filtro = document.getElementById("busca").value.trim().toLowerCase();
  const lista = document.getElementById("lista");
  lista.innerHTML = "";
  Object.keys(contatos).sort().forEach(chave => {
    if (filtro && !chave.includes(filtro)) return;
    const c = contatos[chave];
    const li = document.createElement("li");
    li.textContent = c.nome + " — " + c.telefone + " ";
    const cat = document.createElement("span");
    cat.className = "cat";
    cat.textContent = "(" + c.categoria + ") ";
    const botao = document.createElement("button");
    botao.textContent = "Excluir";
    botao.onclick = () => excluir(chave);
    li.appendChild(cat);
    li.appendChild(botao);
    lista.appendChild(li);
  });
}

document.getElementById("salvar").addEventListener("click", () => {
  const nome = document.getElementById("nome").value;
  const telefone = document.getElementById("telefone").value;
  const msg = document.getElementById("msg");
  if (!nome.trim() || !telefone.trim()) {
    msg.textContent = "Preencha o nome e o telefone.";
    return;
  }
  inserirOuAtualizar(nome, document.getElementById("categoria").value, telefone);
  msg.textContent = "";
  document.getElementById("nome").value = "";
  document.getElementById("telefone").value = "";
  mostrar();
});

document.getElementById("busca").addEventListener("input", mostrar);

carregar();
mostrar();
