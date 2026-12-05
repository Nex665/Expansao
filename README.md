# 📇 Contatos Úteis do Grupo

Uma aplicação web simples e responsiva para cadastrar, organizar, consultar e administrar contatos úteis de pessoas e serviços.

O projeto foi desenvolvido com o objetivo de facilitar o compartilhamento e a organização de informações de contato, oferecendo uma interface intuitiva e de fácil utilização.

## ✨ Funcionalidades

- **Cadastro de contatos:** registre nomes, categorias e telefones.
- **Consulta e pesquisa:** encontre contatos pelo nome (a busca ignora acentos e maiúsculas).
- **Edição:** atualize as informações dos contatos cadastrados.
- **Exclusão:** remova contatos com confirmação antes da operação.
- **Validação de dados:** verificação dos campos obrigatórios e do formato dos telefones.
- **Formatação automática:** organização dos números de telefone durante a digitação.
- **Proteção básica de nomes:** bloqueio de termos inadequados (lista organizada no início do `script.js`, comparação por palavra inteira, sem acentos e com variações simples). Não identifica todos os casos de duplo sentido.
- **Nomes duplicados:** recusados, inclusive quando diferem só por acentuação ou espaços.
- **Armazenamento local:** os contatos permanecem salvos no navegador; dados salvos inválidos são ignorados sem quebrar a página.

## 🛠️ Tecnologias utilizadas

- HTML5 — estrutura da aplicação.
- CSS3 — estilização e responsividade.
- JavaScript — funcionalidades, validações e manipulação dos contatos.
- LocalStorage — armazenamento dos dados no navegador.

## 📂 Organização dos arquivos

```text
Expansao/
│
├── index.html
├── styles.css
├── script.js
├── testes_automatizados.py
└── README.md
```

## 🚀 Como executar

1. Faça o download ou clone este repositório.
2. Mantenha os arquivos HTML, CSS e JavaScript na mesma pasta.
3. Abra o arquivo `index.html` em um navegador.
4. Comece a cadastrar e consultar seus contatos.

Não é necessário instalar dependências ou configurar um servidor.

## 🧪 Testes automatizados

O arquivo `testes_automatizados.py` abre o site em um navegador (Chromium, via Playwright) e verifica cadastro, busca, edição, exclusão, validações, persistência, acessibilidade básica e telas pequenas.

```text
pip install playwright
playwright install chromium
python testes_automatizados.py index.html
```

O resultado (testes aprovados e reprovados) aparece no terminal e é gravado em `resultados_testes.json`.

## 💾 Armazenamento dos dados

Os contatos são armazenados localmente no navegador por meio do `LocalStorage`.

Isso significa que os dados ficam associados ao navegador e ao dispositivo utilizados. Eles não são enviados para um banco de dados ou servidor externo.

## 📱 Responsividade

A interface foi desenvolvida para se adaptar a diferentes tamanhos de tela, permitindo a utilização tanto em computadores quanto em dispositivos móveis.

---

**Projeto:** Contatos Úteis 
**Repositório:** [Nex665/Expansao](https://github.com/Nex665/Expansao)

Desenvolvido como um projeto de aplicação prática de conhecimentos em desenvolvimento web.