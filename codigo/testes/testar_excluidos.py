"""
Itens excluídos no painel não voltam, e consoles/itens sem relação que ainda escapavam (dez/2026).
Uso: python codigo/testes/testar_excluidos.py
"""
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # módulos de codigo/
import banco  # noqa: E402
from extrator import extrair  # noqa: E402

erros = 0


def confere(nome, ok, extra=""):
    global erros
    erros += not ok
    print("✅" if ok else "❌", nome, "" if ok else extra)


def anuncio(titulo, preco="199,00"):
    return f"[MERCADO LIVRE] {titulo}\nPor: R$ {preco} no Pix"


SAI = [
    ("CORRE: Nintendo Switch 2 (nacional)", "3.500,00"),
    ("VOLTOU Nintendo Switch 2 (nacional)", "3.500,00"),
    ("APENAS 3: Nintendo Switch 2 + Mario Kart World (nacional)", "3.900,00"),
    ("VOLTOU: Switch 2 + EA Sports FC 27 (nacional)", "3.900,00"),
    ("Nintendo Switch 2 pelado (nacional)", "3.300,00"),
    ("Nintendo Switch 2 The Legend Of Zelda 40th Anniversary Edition", "4.100,00"),
    ("Nintendo Switch 2 Ed. Limitada 40 anos de Zelda", "4.100,00"),
    ("Nintendo Switch 2 Ea Sports Fc 27 Preto", "3.900,00"),
    ("Bundle PS5 com disco + Astro Bot + Gran Turismo 7", "4.349,00"),
    ("PC/Console portátil Lenovo Legion Go S AMD Ryzen Z2 GO 32GB 1TB SSD - Steam OS", "4.900,00"),
    ("Basike Power Bank 65W, Carregador Portátil Universal 20000mAh", "199,00"),
    ("Gopro Hero Bundle", "1.200,00"),
    ("Suporte Articulado Zinnia Nimbo 110, Pistão a Gás, 13-32 Pol", "199,00"),
    ("Controle Sem Fio Husky Hunter RGB - PC, Androide e iOS", "199,00"),
]
FICA = [
    ("Nintendo Switch 2 Pro Controller - Preto", "acessorio"),
    ("Case PowerA para Nintendo Switch 2", "acessorio"),
    ("Tampas do console PS5 Slim", "acessorio"),
    ("PlayStation Portal - Branco - PS5", "acessorio"),
    ("Controle Gamer GameSir Pocket Taco Vertical para Android, PC e Nintendo Switch", "acessorio"),
    ("VOLTOU CUPOM Controle Dualsense Branco", "acessorio"),
    ("Mario Kart World - Nintendo Switch 2", "jogo"),
    ("God of War Laufey - PS5", "jogo"),
    ("Nintendo Switch Sports - Nintendo Switch", "jogo"),
    ("The Legend of Zelda: Ocarina of Time Remake - Nintendo Switch 2", "jogo"),
]
for t, p in SAI:
    o = extrair(anuncio(t, p))
    confere(f"ignorado: {t}", o is None, f"-> {o and (o.tipo, o.jogo)}")
for t, tipo in FICA:
    o = extrair(anuncio(t))
    confere(f"fica ({tipo}): {t}", bool(o) and o.tipo == tipo, f"-> {o and (o.tipo, o.jogo)}")
o = extrair(anuncio("VOLTOU CUPOM Controle Dualsense Branco"))
confere("chamada sai do nome", bool(o) and o.jogo == "Controle Dualsense Branco", o and o.jogo)

# ---------------------------------------------------------------- memória dos excluídos
db = banco.conectar(os.path.join(tempfile.mkdtemp(), "t.db"))
of = lambda t: extrair(anuncio(t))
jid = banco.obter_ou_criar_jogo(db, of("Controle Hori Split Pad Sonic - Switch"))
banco.excluir_jogo(db, jid, lembrar=True)
confere("excluído não volta", bool(banco.produto_bloqueado(db, of("Controle Hori Split Pad Sonic - Switch"))))
confere("outra cor/modelo continua entrando", not banco.produto_bloqueado(db, of("Controle Hori Split Pad Pikachu - Switch")))
jid = banco.obter_ou_criar_jogo(db, of("Mega Man X Collection - PS5"))
banco.excluir_jogo(db, jid, lembrar=True)
confere("vale só para o mesmo console", not banco.produto_bloqueado(db, of("Mega Man X Collection - PS4")))
confere("jogo parecido não é bloqueado", not banco.produto_bloqueado(db, of("Mega Man Star Force Collection - PS5")))
a = banco.criar_jogo(db, "Hollow Knight", "hollow knight", "PS5")
b = banco.criar_jogo(db, "Hollow Knight nacional", "hollow knight", "PS5")
banco.excluir_jogo(db, b, lembrar=True)
confere("excluir uma cópia não bloqueia o jogo que ficou", not banco.produto_bloqueado(db, of("Hollow Knight - PS5")))
jid = banco.obter_ou_criar_jogo(db, of("Ever Oasis - Switch"))
banco.excluir_jogo(db, jid)
confere("sem 'lembrar' volta normalmente", not banco.produto_bloqueado(db, of("Ever Oasis - Switch")))
banco.desbloquear(db, "Mega Man X Collection", "PS5")
confere("liberado volta", not banco.produto_bloqueado(db, of("Mega Man X Collection - PS5")))

print("\nTudo certo." if not erros else f"\n{erros} caso(s) com problema.")
