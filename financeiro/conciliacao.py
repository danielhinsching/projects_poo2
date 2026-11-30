from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento


class Conciliacao:

    def __init__(self, debitos: list[Lancamento], creditos: list[Lancamento]) -> None:
        self._validar_lista(debitos, Lancamento.DEBITO, "debitos")
        self._validar_lista(creditos, Lancamento.CREDITO, "creditos")
        self._debitos = list(debitos)
        self._creditos = list(creditos)

    @classmethod
    def de_fechamento(cls, fechamento: Fechamento) -> "Conciliacao":
        if not isinstance(fechamento, Fechamento):
            raise ValueError("de_fechamento espera um Fechamento")
        # Só transferências entram: elas têm um débito numa conta que deve bater com o
        # crédito em outra. Receitas e despesas comuns não têm contrapartida para conferir.
        lancamentos = [l for l in fechamento.lancamentos if l.eh_transferencia()]
        debitos = [l for l in lancamentos if l.eh_debito()]
        creditos = [l for l in lancamentos if l.eh_credito()]
        return cls(debitos, creditos)

    @staticmethod
    def _validar_lista(lancamentos: list[Lancamento], tipo: str, nome_lista: str) -> None:
        for lancamento in lancamentos:
            if not isinstance(lancamento, Lancamento):
                raise ValueError(f"A lista de {nome_lista} só pode conter objetos Lancamento")
            if lancamento.tipo != tipo:
                raise ValueError(
                    f"Lançamento {lancamento.descricao!r} é do tipo {lancamento.tipo!r} "
                    f"e não pode estar na lista de {nome_lista}"
                )

    @property
    def debitos(self) -> list[Lancamento]:
        return list(self._debitos)

    @property
    def creditos(self) -> list[Lancamento]:
        return list(self._creditos)

    def total_debitos(self) -> float:
        return round(sum(l.valor for l in self._debitos), 2)

    def total_creditos(self) -> float:
        return round(sum(l.valor for l in self._creditos), 2)

    def diferenca(self) -> float:
        """Débitos − créditos: positivo = faltam créditos; negativo = sobram créditos."""
        return round(self.total_debitos() - self.total_creditos(), 2)

    def esta_conciliada(self) -> bool:
        return self.diferenca() == 0

    def validar(self) -> None:
        if not self.esta_conciliada():
            raise ValueError(
                f"Conciliação falhou: débitos R$ {self.total_debitos():.2f} ≠ "
                f"créditos R$ {self.total_creditos():.2f} "
                f"(diferença R$ {abs(self.diferenca()):.2f})"
            )

    def __repr__(self) -> str:
        estado = "conciliada" if self.esta_conciliada() else "pendente"
        return (
            f"Conciliacao(débitos={self.total_debitos():.2f}, "
            f"créditos={self.total_creditos():.2f}, {estado})"
        )
