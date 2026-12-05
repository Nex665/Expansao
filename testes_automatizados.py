"""Testes automatizados do site Contatos Úteis do Grupo (Playwright + Chromium).

Uso:  python testes_automatizados.py [caminho/para/index.html]
Requisitos: pip install playwright && playwright install chromium
Cada grupo de testes usa um navegador limpo (localStorage vazio).
"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright

caminho = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "index.html").resolve()
URL = caminho.as_uri()
resultados = []

def ok(grupo, nome, cond, detalhe=""):
    resultados.append({"grupo": grupo, "teste": nome, "ok": bool(cond), "detalhe": str(detalhe)[:160]})

class Pagina:
    def __init__(self, browser, largura=1000, altura=900, mobile=False, dialogo="accept"):
        kw = dict(viewport={"width": largura, "height": altura})
        if mobile: kw.update(is_mobile=True, has_touch=True)
        self.ctx = browser.new_context(**kw); self.pg = self.ctx.new_page(); self.erros = []
        self.pg.on("pageerror", lambda e: self.erros.append(str(e)))
        self.pg.on("dialog", lambda d: d.accept() if dialogo == "accept" else d.dismiss())
        self.pg.goto(URL)
    def nomes(self): return [t.strip() for t in self.pg.locator("#lista li.contato .nome").all_inner_texts()]
    def add(self, n, c, t):
        self.pg.fill("#nome", n); self.pg.select_option("#categoria", c)
        self.pg.fill("#telefone", t); self.pg.click("#salvar")
    def erro_nome(self): return self.pg.inner_text("#erro-nome")
    def erro_tel(self): return self.pg.inner_text("#erro-tel")
    def item(self, texto): return self.pg.locator("li.contato", has_text=texto)
    def fechar(self): self.ctx.close()

def rodar():
    with sync_playwright() as p:
        b = p.chromium.launch()

        g = "Cadastro"
        s = Pagina(b)
        ok(g, "estado inicial vazio", "Nenhum contato cadastrado" in s.pg.inner_text("#lista"))
        ok(g, "placeholders de exemplo em nome e telefone", s.pg.get_attribute("#nome", "placeholder").startswith("Ex.:") and s.pg.get_attribute("#telefone", "placeholder").startswith("Ex.:"))
        s.pg.click("#salvar")
        ok(g, "campos obrigatórios vazios são recusados", "Informe o nome" in s.erro_nome() and "Informe o telefone" in s.erro_tel() and s.nomes() == [])
        s.add("Teste Tel", "Outros", "123")
        ok(g, "telefone inválido (123) é recusado", "inválido" in s.erro_tel() and s.nomes() == [])
        s.pg.reload()
        s.add("Teste DDD", "Outros", "(00) 99999-9999")
        ok(g, "DDD iniciado em 0 é recusado", "inválido" in s.erro_tel() and s.nomes() == [])
        s.pg.reload()
        for n, c, t in [("Maria Souza – Eletricista", "Reparos", "(41) 99999-0001"), ("Cássio Peçanha", "Outros", "41 3333-4444"),
                        ("Cuiabá Gás", "Comércio", "41988887777"), ("Disque 192 SAMU", "Emergência", "192"), ("Escola Pitanga", "Outros", "+55 41 3030-2020")]:
            s.add(n, c, t)
        ok(g, "nomes legítimos são aceitos", len(s.nomes()) == 5, s.nomes())
        tels = s.pg.locator("#lista li.contato .tel").all_inner_texts()
        ok(g, "telefones salvos formatados", {"(41) 3333-4444", "(41) 98888-7777", "192", "(41) 3030-2020"} <= set(tels), tels)
        ok(g, "categoria exibida no contato", "Reparos" in s.item("Maria Souza").inner_text())
        s.add("maria souza – eletricista", "Reparos", "(41) 99999-0002")
        ok(g, "nome duplicado é recusado", "Já existe" in s.erro_nome() and len(s.nomes()) == 5)
        s.pg.fill("#nome", ""); s.pg.fill("#telefone", "")
        s.add("Cassio Pecanha", "Outros", "(41) 90000-0000")
        ok(g, "nome duplicado só com acentos diferentes é recusado", "Já existe" in s.erro_nome() and len(s.nomes()) == 5, s.nomes())
        s.fechar()

        g = "Chaves especiais do JavaScript"
        s = Pagina(b)
        for n in ["constructor", "toString", "__proto__", "hasOwnProperty"]:
            s.add(n, "Outros", "(41) 99999-0001"); 
        ok(g, "nomes como constructor, toString, __proto__ e hasOwnProperty são aceitos", len(s.nomes()) == 4, s.nomes())
        s.pg.reload()
        ok(g, "esses nomes continuam salvos após recarregar", len(s.nomes()) == 4, s.nomes())
        ok(g, "sem erros de JavaScript", not s.erros, s.erros)
        s.fechar()

        g = "Proteção de palavras inadequadas"
        s = Pagina(b)
        s.add("Babaca Ltda", "Outros", "(41) 99999-9999")
        ok(g, "termo inadequado simples é bloqueado", "inadequado" in s.erro_nome() and s.nomes() == [])
        s.add("B4b4c4 Ltda", "Outros", "(41) 99999-9999")
        ok(g, "variação com números no lugar de letras é bloqueada", "inadequado" in s.erro_nome() and s.nomes() == [])
        s.add("Filho da Puta Serviços", "Outros", "(41) 99999-9999")
        ok(g, "termo composto (mais de uma palavra) é bloqueado", "inadequado" in s.erro_nome() and s.nomes() == [])
        s.add("BABACA", "Outros", "(41) 99999-9999")
        ok(g, "maiúsculas não escapam do bloqueio", "inadequado" in s.erro_nome() and s.nomes() == [])
        s.pg.reload()
        for n in ["Café Preto", "Pau Brasil Madeiras", "Rola Moça Bar", "Inferno Verde Pizzaria", "Cássio Pudim", "Computador Dicas"]:
            s.add(n, "Outros", "(41) 99999-0001")
        ok(g, "nomes legítimos com palavras comuns não são bloqueados", len(s.nomes()) == 6, s.nomes())
        s.fechar()

        g = "Telefone (máscara e validação)"
        s = Pagina(b)
        def digitar(txt):
            s.pg.fill("#telefone", ""); s.pg.click("#telefone"); s.pg.keyboard.type(txt, delay=5); return s.pg.input_value("#telefone")
        ok(g, "celular digitado vira (DD) 99999-9999", digitar("41999999999") == "(41) 99999-9999")
        ok(g, "fixo digitado vira (DD) 9999-9999", digitar("4133334444") == "(41) 3333-4444")
        ok(g, "número de emergência de 3 dígitos permanece sem máscara", digitar("192") == "192")
        s.pg.fill("#telefone", ""); s.pg.click("#telefone"); s.pg.keyboard.insert_text("+55 41 99999-9999")
        v = s.pg.input_value("#telefone")
        ok(g, "número colado com +55 não é truncado", v == "(41) 99999-9999", v)
        s.pg.fill("#telefone", ""); s.pg.click("#telefone"); s.pg.keyboard.insert_text("(41) 99999-9999")
        ok(g, "número colado já formatado é mantido", s.pg.input_value("#telefone") == "(41) 99999-9999")
        s.fechar()

        g = "Busca"
        s = Pagina(b)
        for n, c, t in [("Cássio Peçanha", "Outros", "(41) 90000-0001"), ("Farmácia Central", "Saúde", "(41) 90000-0002"), ("Padaria do Zé", "Comércio", "(41) 90000-0003")]:
            s.add(n, c, t)
        s.pg.fill("#busca", "cassio"); ok(g, "busca ignora acentos", s.nomes() == ["Cássio Peçanha"], s.nomes())
        s.pg.fill("#busca", "FARM"); ok(g, "busca ignora maiúsculas e aceita parte do nome", s.nomes() == ["Farmácia Central"], s.nomes())
        s.pg.fill("#busca", "zzz"); ok(g, "busca sem resultado mostra mensagem", "Nenhum contato encontrado" in s.pg.inner_text("#lista"))
        s.pg.fill("#busca", ""); ok(g, "limpar a busca mostra todos", len(s.nomes()) == 3)
        s.fechar()

        g = "Edição"
        s = Pagina(b)
        for n, c, t in [("Cuiabá Gás", "Comércio", "(41) 90000-0001"), ("Escola Pitanga", "Outros", "(41) 90000-0002"), ("Padaria do Zé", "Comércio", "(41) 90000-0003")]:
            s.add(n, c, t)
        antes = set(s.nomes())
        s.item("Cuiabá Gás").locator("button", has_text="Editar").click()
        ok(g, "Editar carrega os dados no formulário", s.pg.inner_text("#titulo-form") == "Editar contato" and s.pg.input_value("#nome") == "Cuiabá Gás" and s.pg.input_value("#telefone") == "(41) 90000-0001")
        s.pg.fill("#nome", "Cuiabá Gás e Água"); s.pg.select_option("#categoria", "Outros"); s.pg.fill("#telefone", "(41) 97777-1234"); s.pg.click("#salvar")
        depois = s.nomes()
        ok(g, "alteração aparece na lista sem duplicar", "Cuiabá Gás e Água" in depois and "Cuiabá Gás" not in depois and len(depois) == 3, depois)
        ok(g, "demais contatos são preservados", (antes - {"Cuiabá Gás"}) <= set(depois))
        txt = s.item("Cuiabá Gás e Água").inner_text()
        ok(g, "categoria e telefone atualizados", "Outros" in txt and "(41) 97777-1234" in txt, txt.replace("\n", " | "))
        ok(g, "mensagem de atualização e formulário volta ao modo novo", s.pg.inner_text("#status") == "Contato atualizado." and s.pg.inner_text("#titulo-form") == "Novo contato")
        s.pg.fill("#busca", "água"); ok(g, "busca encontra o novo nome", s.nomes() == ["Cuiabá Gás e Água"], s.nomes())
        s.pg.fill("#busca", "cuiabá gás e"); ok(g, "busca parcial do novo nome funciona", len(s.nomes()) == 1)
        s.pg.fill("#busca", "")
        s.item("Escola Pitanga").locator("button", has_text="Editar").click(); s.pg.fill("#telefone", "41 3535-3636"); s.pg.click("#salvar")
        ok(g, "editar só o telefone mantém o contato", "(41) 3535-3636" in s.item("Escola Pitanga").inner_text() and len(s.nomes()) == 3)
        s.item("Escola Pitanga").locator("button", has_text="Editar").click(); s.pg.fill("#nome", "Padaria do Zé"); s.pg.click("#salvar")
        ok(g, "editar para nome de outro contato é recusado", "Já existe" in s.erro_nome() and "Escola Pitanga" in s.nomes())
        s.pg.fill("#nome", "Escola Pitanga"); s.pg.fill("#telefone", "12"); s.pg.click("#salvar")
        ok(g, "validação de telefone vale também na edição", "inválido" in s.erro_tel())
        s.pg.fill("#telefone", "(41) 3535-3636"); s.pg.fill("#nome", "Babaca"); s.pg.click("#salvar")
        ok(g, "proteção de palavras vale também na edição", "inadequado" in s.erro_nome())
        s.pg.click("#cancelar")
        ok(g, "cancelar edição restaura o formulário", s.pg.inner_text("#titulo-form") == "Novo contato" and s.pg.input_value("#nome") == "" and not s.pg.is_visible("#cancelar"))
        s.item("Padaria do Zé").locator("button", has_text="Editar").click(); s.pg.fill("#nome", "Padaria do Zé"); s.pg.click("#salvar")
        ok(g, "salvar sem mudar o nome não gera falso duplicado", len(s.nomes()) == 3 and s.pg.inner_text("#status") == "Contato atualizado.")
        s.fechar()

        g = "Exclusão"
        s = Pagina(b)
        s.add("Contato A", "Outros", "(41) 90000-0001"); s.add("Contato B", "Outros", "(41) 90000-0002")
        s.fechar()
        s = Pagina(b, dialogo="dismiss"); s.add("Contato A", "Outros", "(41) 90000-0001"); s.add("Contato B", "Outros", "(41) 90000-0002")
        s.item("Contato A").locator("button", has_text="Excluir").click()
        ok(g, "cancelar a confirmação mantém o contato", len(s.nomes()) == 2)
        s.fechar()
        s = Pagina(b); s.add("Contato A", "Outros", "(41) 90000-0001"); s.add("Contato B", "Outros", "(41) 90000-0002")
        s.item("Contato A").locator("button", has_text="Excluir").click()
        ok(g, "confirmar remove só o contato escolhido", s.nomes() == ["Contato B"], s.nomes())
        s.pg.reload(); ok(g, "exclusão persiste após recarregar", s.nomes() == ["Contato B"])
        ok(g, "contador atualizado", s.pg.inner_text("#contador") == "1 contato")
        s.item("Contato B").locator("button", has_text="Editar").click(); s.item("Contato B").locator("button", has_text="Excluir").click()
        ok(g, "excluir o contato em edição restaura o formulário", s.pg.inner_text("#titulo-form") == "Novo contato" and s.nomes() == [])
        s.fechar()

        g = "Persistência e dados salvos"
        s = Pagina(b)
        for n, c, t in [("Contato A", "Saúde", "(41) 90000-0001"), ("Contato B", "Reparos", "(41) 90000-0002")]: s.add(n, c, t)
        snap = s.nomes(); s.pg.reload()
        ok(g, "contatos permanecem após recarregar a página", s.nomes() == snap, s.nomes())
        ok(g, "categoria permanece após recarregar", "Saúde" in s.item("Contato A").inner_text())
        s.pg.evaluate("localStorage.setItem('contatosUteis', JSON.stringify({'padaria do zé':{nome:'Padaria do Zé',categoria:'Comércio',telefone:'4199999-0000'}}))"); s.pg.reload()
        ok(g, "dados no formato da primeira versão são lidos", s.nomes() == ["Padaria do Zé"])
        s.item("Padaria").locator("button", has_text="Editar").click(); s.pg.fill("#telefone", "(41) 98888-0000"); s.pg.click("#salvar")
        ok(g, "contato da primeira versão pode ser editado", "(41) 98888-0000" in s.pg.inner_text("#lista"))
        s.fechar()
        for rotulo, valor in [("lista no lugar de objeto", "[1,2]"), ("contato sem telefone", '{"x":{"nome":"A"}}'), ("valor numérico", '{"x":5}'), ("JSON inválido", "{ruim")]:
            s = Pagina(b); s.pg.evaluate("v => localStorage.setItem('contatosUteis', v)", valor); s.erros.clear(); s.pg.reload()
            s.add("Contato Novo", "Outros", "(41) 90000-0001")
            ok(g, f"dados corrompidos ({rotulo}) não quebram a página", not s.erros and "Contato Novo" in s.nomes(), s.erros)
            s.fechar()

        g = "Acessibilidade e estrutura"
        s = Pagina(b)
        rot = s.pg.evaluate("[...document.querySelectorAll('input:not([type=hidden]), select')].every(e => document.querySelector('label[for=\"'+e.id+'\"]'))")
        ok(g, "todos os campos têm rótulo associado", rot)
        ok(g, "mensagens de erro usam role=alert e aria-describedby", s.pg.get_attribute("#erro-nome", "role") == "alert" and "erro-nome" in s.pg.get_attribute("#nome", "aria-describedby") and "erro-tel" in s.pg.get_attribute("#telefone", "aria-describedby"))
        ok(g, "status usa aria-live", s.pg.get_attribute("#status", "aria-live") == "polite")
        s.pg.fill("#nome", "Ok"); s.pg.fill("#telefone", "123"); s.pg.click("#salvar")
        ok(g, "foco vai para o campo com erro", s.pg.evaluate("document.activeElement.id") == "telefone")
        ok(g, "idioma da página é pt-BR", s.pg.evaluate("document.documentElement.lang") == "pt-BR")
        ok(g, "título e cabeçalho da página são 'Contatos Úteis do Grupo'", s.pg.title() == "Contatos Úteis do Grupo" and s.pg.inner_text("h1") == "Contatos Úteis do Grupo", (s.pg.title(), s.pg.inner_text("h1")))
        s.fechar()

        g = "Telas pequenas e grandes"
        s = Pagina(b, 375, 700, mobile=True)
        s.add("Maria Souza – Eletricista com nome bem comprido para testar a quebra de linha", "Reparos", "(41) 99999-0001")
        ok(g, "celular (375 px): sem rolagem horizontal", s.pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), s.pg.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
        alturas = s.pg.evaluate("[...document.querySelectorAll('button:not([hidden])')].map(b => Math.round(b.getBoundingClientRect().height))")
        ok(g, "celular: todos os botões visíveis têm altura de pelo menos 44 px", alturas and min(alturas) >= 44, alturas)
        ok(g, "celular: botões do contato visíveis", s.pg.locator("li.contato button").first.is_visible())
        s.fechar()
        s = Pagina(b, 320, 600, mobile=True); s.add("Contato A", "Outros", "(41) 90000-0001")
        ok(g, "tela muito estreita (320 px): sem rolagem horizontal", s.pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
        s.fechar()
        s = Pagina(b, 1280, 800); s.add("Contato A", "Outros", "(41) 90000-0001")
        ok(g, "computador (1280 px): sem rolagem horizontal", s.pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
        s.fechar()
        b.close()

rodar()
total = len(resultados); aprovados = sum(r["ok"] for r in resultados)
print(json.dumps({"arquivo": str(caminho), "total": total, "aprovados": aprovados, "reprovados": total - aprovados}, ensure_ascii=False))
for r in resultados:
    if not r["ok"]: print("FALHOU:", r["grupo"], "|", r["teste"], "|", r["detalhe"])
pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "resultados_testes.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=1), encoding="utf-8")
