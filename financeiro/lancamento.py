import math
from datetime import date

from financeiro.categoria import Categoria


class Lancamento:

    DEBITO = "debito"
    CREDITO = "credito"
    TIPOS = (DEBITO, CREDITO)

    def __init__(
        self, descricao: str, valor: float, data: date, categoria: Categoria, tipo: str
    ) -> None:
        if tipo not in self.TIPOS:
            raise ValueError(
                f"Tipo inválido: {tipo!r}. Use Lancamento.DEBITO ou Lancamento.CREDITO"
            )
        if not isinstance(data, date):
            raise ValueError("Data do lançamento deve ser um datetime.date")
        if not isinstance(categoria, Categoria):
            raise ValueError("Categoria do lançamento deve ser uma Categoria")
        self.descricao = descricao
        self.valor = valor
        self._data = data
        self._categoria = categoria
        self._tipo = tipo

    @property
    def descricao(self) -> str:
        return self._descricao

    @descricao.setter
    def descricao(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("Descrição do lançamento não pode ser vazia")
        self._descricao = valor.strip()

    @property
    def valor(self) -> float:
        return self._valor

    @valor.setter
    def valor(self, valor: float) -> None:
        if (
            not isinstance(valor, (int, float))
            or isinstance(valor, bool)
            or not math.isfinite(valor)
            or valor <= 0
        ):
            raise ValueError(
                "Valor do lançamento deve ser um número finito e positivo (o sinal vem do tipo)"
            )
        self._valor = float(valor)

    @property
    def data(self) -> date:
        return self._data

    @property
    def categoria(self) -> Categoria:
        return self._categoria

    @property
    def tipo(self) -> str:
        return self._tipo

    def eh_debito(self) -> bool:
        return self._tipo == self.DEBITO

    def eh_credito(self) -> bool:
        return self._tipo == self.CREDITO

    def valor_com_sinal(self) -> float:
        return -self._valor if self.eh_debito() else self._valor

    def __repr__(self) -> str:
        return (
            f"Lancamento({self._descricao!r}, {self._valor:.2f}, "
            f"{self._data.isoformat()}, {self._tipo})"
        )
