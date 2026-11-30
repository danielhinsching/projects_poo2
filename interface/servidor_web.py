"""Servidor local (só biblioteca padrão) que expõe o pacote `financeiro` para a tela web."""
import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from financeiro.categoria import Categoria
from financeiro.conciliacao import Conciliacao
from financeiro.conta import Conta
from financeiro.extrato import Extrato
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento
from financeiro.transferencia import Transferencia

PASTA_WEB = Path(__file__).parent / "web"
PORTA = 3000


class Estado:
    """Dados em memória: categorias, fechamentos já fechados e o período aberto."""

    def __init__(self) -> None:
        self.categorias: list[Categoria] = []
        self.contas: list[Conta] = []
        self._categoria_transferencia = Categoria("Transferência")
        self.fechados: list[Fechamento] = []
        self.aberto = Fechamento()

    def _categoria(self, nome: str) -> Categoria:
        for categoria in self.categorias:
            if categoria.nome == nome:
                return categoria
        raise ValueError(f"Categoria {nome!r} não encontrada")

    def _conta(self, nome: str) -> Conta:
        for conta in self.contas:
            if conta.nome == nome:
                return conta
        raise ValueError(f"Conta {nome!r} não encontrada")

    def _lancamento(self, indice: int) -> Lancamento:
        lancamentos = self.aberto.lancamentos
        if not 0 <= indice < len(lancamentos):
            raise ValueError("Lançamento não encontrado")
        return lancamentos[indice]

    def snapshot(self) -> dict:
        conciliacao = Conciliacao.de_fechamento(self.aberto)
        efeito = self.aberto.saldo_por_conta()
        return {
            "categorias": [c.nome for c in self.categorias],
            "contas": [
                {
                    "nome": c.nome,
                    "saldo": round(c.saldo, 2),
                    "previsto": round(c.saldo + efeito.get(c, 0.0), 2),
                }
                for c in self.contas
            ],
            "lancamentos": [
                {
                    "descricao": l.descricao,
                    "valor": l.valor,
                    "data": l.data.isoformat(),
                    "categoria": l.categoria.nome,
                    "tipo": l.tipo,
                    "conta": l.conta.nome if l.conta else "",
                    "transferencia": l.eh_transferencia(),
                }
                for l in self.aberto.lancamentos
            ],
            "total_debitos": self.aberto.total_debitos(),
            "total_creditos": self.aberto.total_creditos(),
            "saldo": self.aberto.saldo(),
            "conciliada": conciliacao.esta_conciliada(),
            "diferenca": conciliacao.diferenca(),
            "fechamentos": len(self.fechados),
        }

    def acao(self, nome: str, dados: dict) -> dict:
        if nome == "categoria":
            nova = Categoria(dados.get("nome", ""))
            if any(c.nome == nova.nome for c in self.categorias):
                raise ValueError(f"Categoria {nova.nome!r} já existe")
            self.categorias.append(nova)
        elif nome == "remover_categoria":
            categoria = self._categoria(dados.get("nome", ""))
            em_uso = any(
                l.categoria is categoria
                for f in [self.aberto, *self.fechados]
                for l in f.lancamentos
            )
            if em_uso:
                raise ValueError(
                    f"Categoria {categoria.nome!r} possui lançamentos e não pode ser apagada"
                )
            self.categorias.remove(categoria)
        elif nome == "conta":
            try:
                saldo_inicial = float(dados.get("saldo_inicial") or 0)
            except (TypeError, ValueError):
                raise ValueError("Saldo inicial inválido")
            nova_conta = Conta(dados.get("nome", ""), saldo_inicial)
            if any(c.nome == nova_conta.nome for c in self.contas):
                raise ValueError(f"Conta {nova_conta.nome!r} já existe")
            self.contas.append(nova_conta)
        elif nome == "remover_conta":
            conta = self._conta(dados.get("nome", ""))
            if any(
                l.conta is conta for f in [self.aberto, *self.fechados] for l in f.lancamentos
            ):
                raise ValueError(
                    f"Conta {conta.nome!r} possui lançamentos e não pode ser apagada"
                )
            self.contas.remove(conta)
        elif nome == "transferencia":
            try:
                valor = float(dados.get("valor"))
                data = date.fromisoformat(dados.get("data", ""))
            except (TypeError, ValueError):
                raise ValueError("Valor ou data inválidos")
            origem = self._conta(dados.get("origem", ""))
            destino = self._conta(dados.get("destino", ""))
            self.aberto.adicionar_transferencia(
                Transferencia(origem, destino, valor, data, self._categoria_transferencia)
            )
        elif nome == "lancamento":
            try:
                valor = float(dados.get("valor"))
                data = date.fromisoformat(dados.get("data", ""))
            except (TypeError, ValueError):
                raise ValueError("Valor ou data inválidos")
            nome_conta = dados.get("conta", "")
            self.aberto.adicionar(
                Lancamento(
                    dados.get("descricao", ""),
                    valor,
                    data,
                    self._categoria(dados.get("categoria", "")),
                    dados.get("tipo", ""),
                    self._conta(nome_conta) if nome_conta else None,
                )
            )
        elif nome == "remover":
            self.aberto.remover(self._lancamento(int(dados.get("indice", -1))))
        elif nome == "fechar":
            self.aberto.fechar()
            self.fechados.append(self.aberto)
            self.aberto = Fechamento()
        elif nome == "extrato":
            try:
                mes, ano = int(dados.get("mes")), int(dados.get("ano"))
            except (TypeError, ValueError):
                raise ValueError("Mês ou ano inválidos")
            return {"extrato": Extrato(mes, ano, self.fechados).resumo()}
        else:
            raise ValueError("Ação desconhecida")
        return {}


estado = Estado()


class Handler(BaseHTTPRequestHandler):
    def _enviar(self, status: int, tipo: str, bruto: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(bruto)))
        self.end_headers()
        self.wfile.write(bruto)

    def _json(self, status: int, corpo: dict) -> None:
        bruto = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self._enviar(status, "application/json; charset=utf-8", bruto)

    def do_GET(self) -> None:
        if self.path == "/api/estado":
            self._json(200, estado.snapshot())
        elif self.path in ("/", "/index.html"):
            self._enviar(200, "text/html; charset=utf-8", (PASTA_WEB / "index.html").read_bytes())
        else:
            self._json(404, {"erro": "Não encontrado"})

    def do_POST(self) -> None:
        if not self.path.startswith("/api/"):
            return self._json(404, {"erro": "Não encontrado"})
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
            extra = estado.acao(self.path[len("/api/"):], dados)
            self._json(200, {**estado.snapshot(), **extra})
        except ValueError as erro:
            self._json(400, {"erro": str(erro)})

    def log_message(self, formato: str, *args) -> None:
        pass


def main() -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", PORTA), Handler)
    print(f"Rodando em http://localhost:{PORTA}  (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
