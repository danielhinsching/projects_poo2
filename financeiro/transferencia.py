import math
from datetime import date

from financeiro.categoria import Categoria
from financeiro.conta import Conta
from financeiro.lancamento import Lancamento


class Transferencia:
    """Move dinheiro de uma conta para outra: um débito na origem e um crédito no destino."""

    def __init__(
        self,
        origem: Conta,
        destino: Conta,
        valor: float,
        data: date,
        categoria: Categoria,
        descricao: str = "Transferência",
    ) -> None:
        if not isinstance(origem, Conta) or not isinstance(destino, Conta):
            raise ValueError("Origem e destino da transferência devem ser Conta")
        if origem is destino:
            raise ValueError("Origem e destino devem ser contas diferentes")
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
            or not math.isfinite(valor)
            or valor <= 0
        ):
            raise ValueError("Valor da transferência deve ser um número finito e positivo")
        self._origem = origem
        self._destino = destino
        self._debito = Lancamento(
            descricao, valor, data, categoria, Lancamento.DEBITO, origem
        )
        self._credito = Lancamento(
            descricao, valor, data, categoria, Lancamento.CREDITO, destino
        )
        self._debito._vincular_transferencia(self)
        self._credito._vincular_transferencia(self)

    @property
    def origem(self) -> Conta:
        return self._origem

    @property
    def destino(self) -> Conta:
        return self._destino

    @property
    def valor(self) -> float:
        return self._debito.valor

    @property
    def data(self) -> date:
        return self._debito.data

    @property
    def debito(self) -> Lancamento:
        return self._debito

    @property
    def credito(self) -> Lancamento:
        return self._credito

    @property
    def lancamentos(self) -> tuple[Lancamento, Lancamento]:
        return (self._debito, self._credito)

    def __repr__(self) -> str:
        return (
            f"Transferencia({self._origem.nome!r} -> {self._destino.nome!r}, "
            f"{self.valor:.2f}, {self.data.isoformat()})"
        )
