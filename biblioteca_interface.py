"""Projeto final – IF Baiano, Campus Senhor do Bonfim.
Professor Clayton Cirqueira | Projeto de Engenharia de Software.
Execute: python biblioteca.py | Testes: python biblioteca.py --teste
"""
from dataclasses import dataclass, asdict
from datetime import date
from pathlib import Path
import json
import sys
import tkinter as tk
from tkinter import ttk, messagebox

@dataclass
class Autor:
    id: int
    nome: str

@dataclass
class Livro:
    id: int
    titulo: str
    autor_id: int

@dataclass
class Usuario:
    id: int
    nome: str

@dataclass
class Emprestimo:
    id: int
    livro_id: int
    usuario_id: int
    inicio: str
    devolucao: str = ''

class Biblioteca:
    # Cada coleção contém objetos de uma classe do domínio.
    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else None
        self.autores, self.livros, self.usuarios, self.emprestimos = [], [], [], []
        if self.caminho and self.caminho.exists():
            dados = json.loads(self.caminho.read_text(encoding='utf-8'))
            for nome, classe in [('autores', Autor), ('livros', Livro), ('usuarios', Usuario), ('emprestimos', Emprestimo)]:
                setattr(self, nome, [classe(**item) for item in dados[nome]])

    def salvar(self):
        if self.caminho:
            dados = {n: [asdict(x) for x in getattr(self, n)] for n in ('autores','livros','usuarios','emprestimos')}
            temporario = self.caminho.with_suffix('.tmp')
            temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')
            temporario.replace(self.caminho)

    @staticmethod
    def proximo(lista):
        return max((x.id for x in lista), default=0) + 1

    @staticmethod
    def buscar(lista, codigo):
        for item in lista:
            if item.id == codigo:
                return item
        raise ValueError('Código não encontrado.')

    def cadastrar_livro(self, titulo, autor):
        titulo, autor = titulo.strip(), autor.strip()
        if not titulo or not autor:
            raise ValueError('Informe título e autor.')
        pessoa = next((a for a in self.autores if a.nome.casefold() == autor.casefold()), None)
        if pessoa is None:
            pessoa = Autor(self.proximo(self.autores), autor)
            self.autores.append(pessoa)
        livro = Livro(self.proximo(self.livros), titulo, pessoa.id)
        self.livros.append(livro)
        self.salvar()
        return livro

    def cadastrar_usuario(self, nome):
        if not nome.strip():
            raise ValueError('Informe o nome.')
        usuario = Usuario(self.proximo(self.usuarios), nome.strip())
        self.usuarios.append(usuario)
        self.salvar()
        return usuario

    def disponivel(self, livro_id):
        return not any(e.livro_id == livro_id and not e.devolucao for e in self.emprestimos)

    def emprestar(self, livro_id, usuario_id):
        self.buscar(self.livros, livro_id)
        self.buscar(self.usuarios, usuario_id)
        if not self.disponivel(livro_id):
            raise ValueError('Livro já emprestado.')
        e = Emprestimo(self.proximo(self.emprestimos), livro_id, usuario_id, date.today().isoformat())
        self.emprestimos.append(e)
        self.salvar()
        return e

    def devolver(self, codigo):
        e = self.buscar(self.emprestimos, codigo)
        if e.devolucao:
            raise ValueError('Empréstimo já devolvido.')
        e.devolucao = date.today().isoformat()
        self.salvar()

class Aplicacao:
    """Interface gráfica: recebe ações e delega as regras à classe Biblioteca."""
    BG, NAV, WHITE, INK, MUTED, GREEN = '#f2f5f8', '#17324d', '#ffffff', '#172b40', '#52677b', '#087d69'

    def __init__(self, janela, biblioteca):
        self.janela, self.b = janela, biblioteca
        janela.title('Biblioteca • IF Baiano')
        janela.geometry('1100x680')
        janela.minsize(850, 570)
        janela.configure(bg=self.BG)
        estilo = ttk.Style(janela)
        estilo.theme_use('clam')
        estilo.configure('.', font=('Segoe UI', 10))
        estilo.configure('Treeview', background=self.WHITE, fieldbackground=self.WHITE, foreground=self.INK, rowheight=34, borderwidth=0)
        estilo.configure('Treeview.Heading', background='#e8eef4', foreground=self.INK, relief='flat', font=('Segoe UI', 10, 'bold'), padding=8)
        estilo.map('Treeview', background=[('selected', '#cdece5')], foreground=[('selected', self.INK)])
        estilo.configure('TEntry', padding=7)
        estilo.configure('TCombobox', padding=6)
        estilo.configure('Acao.TButton', background=self.GREEN, foreground=self.WHITE, padding=(14, 9), borderwidth=0, font=('Segoe UI', 10, 'bold'))
        estilo.map('Acao.TButton', background=[('active', '#066655')], foreground=[('active', self.WHITE)])
        estilo.configure('TButton', padding=(10, 7))
        self.menu = tk.Frame(janela, bg=self.NAV, width=205)
        self.menu.pack(side='left', fill='y'); self.menu.pack_propagate(False)
        self.rotulo(self.menu, 'IF BAIANO', 11, '#8dd9c5', self.NAV, True).pack(anchor='w', padx=20, pady=(28, 4))
        self.rotulo(self.menu, 'Biblioteca', 22, self.WHITE, self.NAV, True).pack(anchor='w', padx=20)
        self.rotulo(self.menu, 'Projeto de Engenharia\nde Software', 10, '#b8cad9', self.NAV).pack(anchor='w', padx=20, pady=(4, 30))
        self.botoes = {}
        for nome in ('Visão geral', 'Livros', 'Usuários', 'Empréstimos'):
            botao = tk.Button(self.menu, text=nome, anchor='w', padx=20, pady=13, font=('Segoe UI', 11), bd=0, relief='flat', fg=self.WHITE, bg=self.NAV, activebackground='#28506b', activeforeground=self.WHITE, cursor='hand2', command=lambda n=nome: self.mostrar(n))
            botao.pack(fill='x', padx=8, pady=2); self.botoes[nome] = botao
        self.rotulo(self.menu, 'Campus Senhor do Bonfim\nProfessor Clayton Cirqueira', 9, '#b8cad9', self.NAV).pack(side='bottom', anchor='w', padx=16, pady=22)
        self.painel = tk.Frame(janela, bg=self.BG)
        self.painel.pack(side='left', fill='both', expand=True, padx=24, pady=20)
        self.status = tk.StringVar(value='Sistema pronto.')
        self.rodape = self.rotulo(self.painel, '', 10, self.MUTED, self.BG)
        self.rodape.configure(textvariable=self.status); self.rodape.pack(side='bottom', anchor='w', pady=(12, 0))
        self.conteudo = tk.Frame(self.painel, bg=self.BG); self.conteudo.pack(fill='both', expand=True)
        self.mostrar('Visão geral')

    def rotulo(self, pai, texto, tamanho=10, cor=None, fundo=None, negrito=False):
        return tk.Label(pai, text=texto, bg=fundo or self.WHITE, fg=cor or self.INK, font=('Segoe UI', tamanho, 'bold' if negrito else 'normal'), anchor='w', justify='left')

    def botao(self, pai, texto, acao, principal=True):
        return ttk.Button(pai, text=texto, command=acao, style='Acao.TButton' if principal else 'TButton')

    def mostrar(self, nome):
        self.pagina = nome
        for n, botao in self.botoes.items():
            botao.configure(bg='#28506b' if n == nome else self.NAV)
        for filho in self.conteudo.winfo_children(): filho.destroy()
        subtitulos = {'Visão geral': 'Acompanhe o acervo e as movimentações da biblioteca.', 'Livros': 'Cadastre, pesquise e consulte a disponibilidade do acervo.', 'Usuários': 'Cadastre e consulte os leitores da biblioteca.', 'Empréstimos': 'Registre retiradas, devoluções e consulte o histórico.'}
        self.rotulo(self.conteudo, nome, 25, fundo=self.BG, negrito=True).pack(anchor='w')
        self.rotulo(self.conteudo, subtitulos[nome], 11, self.MUTED, self.BG).pack(anchor='w', pady=(4, 18))
        if nome == 'Visão geral': self.dashboard()
        else: self.tela_registros(nome)

    def dashboard(self):
        b = self.b
        ativos = sum(not e.devolucao for e in b.emprestimos)
        indicadores = [('Livros no acervo', len(b.livros)), ('Disponíveis', len(b.livros)-ativos), ('Usuários', len(b.usuarios)), ('Empréstimos ativos', ativos)]
        faixa = tk.Frame(self.conteudo, bg=self.BG); faixa.pack(fill='x')
        for i, (nome, valor) in enumerate(indicadores):
            faixa.columnconfigure(i, weight=1, uniform='indicadores')
            cartao = tk.Frame(faixa, bg=self.WHITE, padx=12, pady=14, highlightthickness=1, highlightbackground='#dce5ed')
            cartao.grid(row=0, column=i, sticky='nsew', padx=(0, 7 if i < 3 else 0))
            self.rotulo(cartao, nome, 10, self.MUTED).pack(anchor='w')
            self.rotulo(cartao, str(valor), 28, self.GREEN, negrito=True).pack(anchor='w', pady=(6, 0))
        acoes = tk.Frame(self.conteudo, bg=self.WHITE, padx=16, pady=16); acoes.pack(fill='x', pady=16)
        self.rotulo(acoes, 'Ações rápidas', 14, negrito=True).pack(anchor='w', pady=(0, 10))
        linha = tk.Frame(acoes, bg=self.WHITE); linha.pack(fill='x')
        for texto, pagina in [('Cadastrar livro', 'Livros'), ('Cadastrar usuário', 'Usuários'), ('Novo empréstimo', 'Empréstimos')]:
            self.botao(linha, texto, lambda n=pagina: self.mostrar(n)).pack(side='left', padx=(0, 7))
        if not b.livros and not b.usuarios:
            self.botao(acoes, 'Carregar dados de exemplo', self.dados_exemplo, False).pack(anchor='w', pady=(12,0))
        bloco = tk.Frame(self.conteudo, bg=self.WHITE, padx=14, pady=14); bloco.pack(fill='both', expand=True)
        self.rotulo(bloco, 'Movimentações recentes', 14, negrito=True).pack(anchor='w', pady=(0,8))
        tabela = self.criar_tabela(bloco, [('Livro', 200), ('Usuário', 150), ('Data', 95), ('Situação', 100)])
        for e in reversed(b.emprestimos[-8:]):
            tabela.insert('', 'end', values=(b.buscar(b.livros,e.livro_id).titulo, b.buscar(b.usuarios,e.usuario_id).nome, self.data_br(e.inicio), 'Devolvido' if e.devolucao else 'Ativo'))
        if not b.emprestimos: self.rotulo(bloco, 'Nenhum empréstimo registrado.', 10, self.MUTED).pack(anchor='w', pady=(6,0))

    def criar_tabela(self, pai, colunas):
        caixa = tk.Frame(pai, bg=self.WHITE); caixa.pack(fill='both', expand=True)
        t = ttk.Treeview(caixa, columns=[c for c,w in colunas], show='headings', selectmode='browse')
        for c,w in colunas:
            t.heading(c, text=c); t.column(c, width=w, minwidth=45, stretch=c!='ID', anchor='w')
        vertical = ttk.Scrollbar(caixa, orient='vertical', command=t.yview)
        horizontal = ttk.Scrollbar(caixa, orient='horizontal', command=t.xview)
        t.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        caixa.columnconfigure(0, weight=1); caixa.rowconfigure(0, weight=1)
        t.grid(row=0, column=0, sticky='nsew'); vertical.grid(row=0,column=1,sticky='ns'); horizontal.grid(row=1,column=0,sticky='ew')
        t.tag_configure('livre', foreground='#087d69'); t.tag_configure('ocupado', foreground='#ad5720')
        return t

    def campo(self, pai, nome):
        bloco = tk.Frame(pai, bg=self.WHITE); bloco.pack(side='left', fill='x', expand=True, padx=(0,10))
        self.rotulo(bloco, nome, 10, self.MUTED).pack(anchor='w', pady=(0,4))
        entrada = ttk.Entry(bloco); entrada.pack(fill='x'); return entrada

    def tela_registros(self, nome):
        form = tk.Frame(self.conteudo, bg=self.WHITE, padx=16, pady=14); form.pack(fill='x', pady=(0,14))
        self.rotulo(form, {'Livros':'Novo livro','Usuários':'Novo usuário','Empréstimos':'Novo empréstimo'}[nome], 14, negrito=True).pack(anchor='w', pady=(0,10))
        campos = tk.Frame(form, bg=self.WHITE); campos.pack(fill='x')
        if nome == 'Livros':
            self.titulo = self.campo(campos, 'Título do livro'); self.autor = self.campo(campos, 'Autor')
            self.botao(campos, 'Cadastrar', lambda: self.executar(lambda: self.b.cadastrar_livro(self.titulo.get(), self.autor.get()), 'Livro cadastrado.')).pack(side='left', anchor='s')
            self.titulo.focus_set()
            colunas = [('ID',45),('Título',220),('Autor',160),('Situação',100)]
        elif nome == 'Usuários':
            self.nome_usuario = self.campo(campos,'Nome completo')
            self.botao(campos, 'Cadastrar', lambda: self.executar(lambda: self.b.cadastrar_usuario(self.nome_usuario.get()), 'Usuário cadastrado.')).pack(side='left', anchor='s')
            self.nome_usuario.focus_set(); colunas = [('ID',45),('Nome',420)]
        else:
            self.livros_disponiveis = [l for l in self.b.livros if self.b.disponivel(l.id)]
            self.lista_usuarios = list(self.b.usuarios)
            self.combo_livro = self.combo(campos, 'Livro disponível', [f'{l.id} - {l.titulo}' for l in self.livros_disponiveis])
            self.combo_usuario = self.combo(campos, 'Usuário', [f'{u.id} - {u.nome}' for u in self.lista_usuarios])
            self.botao(campos, 'Emprestar', self.emprestar).pack(side='left', anchor='s')
            colunas = [('ID',45),('Livro',160),('Usuário',140),('Retirada',90),('Devolução',90),('Situação',85)]
        bloco = tk.Frame(self.conteudo, bg=self.WHITE, padx=14, pady=14); bloco.pack(fill='both', expand=True)
        barra = tk.Frame(bloco, bg=self.WHITE); barra.pack(fill='x', pady=(0,10))
        self.rotulo(barra, 'Pesquisar:', 10, self.MUTED).pack(side='left', padx=(0,7))
        self.pesquisa = tk.StringVar(); ttk.Entry(barra, textvariable=self.pesquisa, width=24).pack(side='left', fill='x', expand=True)
        if nome == 'Empréstimos': self.botao(barra, 'Devolver selecionado', self.devolver, False).pack(side='right', padx=(8,0))
        self.tabela = self.criar_tabela(bloco,colunas)
        self.contagem = self.rotulo(bloco,'',10,self.MUTED); self.contagem.pack(anchor='w',pady=(8,0))
        self.pesquisa.trace_add('write',lambda *_: self.atualizar_tabela()); self.atualizar_tabela()

    def combo(self, pai, nome, valores):
        bloco = tk.Frame(pai,bg=self.WHITE); bloco.pack(side='left',fill='x',expand=True,padx=(0,10))
        self.rotulo(bloco,nome,10,self.MUTED).pack(anchor='w',pady=(0,4))
        campo = ttk.Combobox(bloco, state='readonly', values=valores, width=18); campo.pack(fill='x')
        if valores: campo.current(0)
        return campo

    @staticmethod
    def data_br(valor):
        return date.fromisoformat(valor).strftime('%d/%m/%Y') if valor else '—'

    def atualizar_tabela(self):
        b = self.b; pagina = self.pagina
        if pagina == 'Livros':
            linhas = [(l.id,l.titulo,b.buscar(b.autores,l.autor_id).nome,'Disponível' if b.disponivel(l.id) else 'Emprestado') for l in b.livros]
        elif pagina == 'Usuários': linhas = [(u.id,u.nome) for u in b.usuarios]
        else:
            linhas = [(e.id,b.buscar(b.livros,e.livro_id).titulo,b.buscar(b.usuarios,e.usuario_id).nome,self.data_br(e.inicio),self.data_br(e.devolucao),'Devolvido' if e.devolucao else 'Ativo') for e in reversed(b.emprestimos)]
        termo = self.pesquisa.get().strip().casefold(); self.tabela.delete(*self.tabela.get_children()); total = 0
        for linha in linhas:
            if termo and termo not in ' '.join(map(str,linha)).casefold(): continue
            tag = 'livre' if linha[-1] in ('Disponível','Devolvido') else 'ocupado' if linha[-1] in ('Emprestado','Ativo') else ''
            self.tabela.insert('', 'end', iid=str(linha[0]),values=linha,tags=(tag,)); total += 1
        self.contagem.configure(text=f'{total} de {len(linhas)} registro(s)')

    def executar(self, acao, mensagem):
        try:
            acao(); self.mostrar(self.pagina); self.status.set(mensagem)
        except (ValueError,OSError) as erro: messagebox.showerror('Atenção',str(erro),parent=self.janela)

    def emprestar(self):
        i,j = self.combo_livro.current(),self.combo_usuario.current()
        if i < 0 or j < 0:
            messagebox.showwarning('Atenção','Cadastre um livro disponível e um usuário primeiro.',parent=self.janela); return
        self.executar(lambda: self.b.emprestar(self.livros_disponiveis[i].id,self.lista_usuarios[j].id),'Empréstimo registrado.')

    def devolver(self):
        selecao = self.tabela.selection()
        if not selecao:
            messagebox.showwarning('Atenção','Selecione um empréstimo na tabela.',parent=self.janela); return
        codigo = int(selecao[0]); e = self.b.buscar(self.b.emprestimos,codigo)
        if e.devolucao:
            messagebox.showinfo('Devolução','Este empréstimo já foi devolvido.',parent=self.janela); return
        if messagebox.askyesno('Confirmar devolução','Confirmar a devolução do livro selecionado?',parent=self.janela):
            self.executar(lambda: self.b.devolver(codigo),'Devolução registrada.')

    def dados_exemplo(self):
        if self.b.livros or self.b.usuarios: return
        if not messagebox.askyesno('Dados de exemplo','Cadastrar três livros e dois leitores fictícios para demonstração?',parent=self.janela): return
        def carregar():
            for titulo,autor in [('Dom Casmurro','Machado de Assis'),('O Pequeno Príncipe','Antoine de Saint-Exupéry'),('Capitães da Areia','Jorge Amado')]: self.b.cadastrar_livro(titulo,autor)
            for nome in ['Ana (exemplo)','Pedro (exemplo)']: self.b.cadastrar_usuario(nome)
            self.b.emprestar(self.b.livros[0].id,self.b.usuarios[0].id)
        self.executar(carregar,'Dados de exemplo cadastrados.')

def testar():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as pasta:
        arquivo = Path(pasta)/'dados.json'
        b = Biblioteca(arquivo)
        l = b.cadastrar_livro('Dom Casmurro','Machado de Assis')
        b.cadastrar_livro('Memórias Póstumas','Machado de Assis')
        assert len(b.autores) == 1
        u = b.cadastrar_usuario('Usuário de teste')
        e = b.emprestar(l.id,u.id)
        assert not b.disponivel(l.id)
        try: b.emprestar(l.id,u.id)
        except ValueError: pass
        else: raise AssertionError('Empréstimo duplicado aceito')
        b.devolver(e.id)
        assert b.disponivel(l.id)
        try: b.devolver(e.id)
        except ValueError: pass
        else: raise AssertionError('Devolução duplicada aceita')
        assert Biblioteca(arquivo).emprestimos[0].devolucao
    print('Testes aprovados: cadastro, autor compartilhado, empréstimo, devolução, persistência e bloqueios.')

if __name__ == '__main__':
    if '--teste' in sys.argv:
        testar()
    else:
        raiz = tk.Tk()
        try:
            Aplicacao(raiz, Biblioteca(Path(__file__).with_name('biblioteca_dados.json')))
        except (OSError, ValueError, KeyError, TypeError) as erro:
            messagebox.showerror('Erro ao abrir dados', str(erro))
            raiz.destroy()
        else:
            raiz.mainloop()
