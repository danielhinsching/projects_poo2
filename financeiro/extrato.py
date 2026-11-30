from financeiro.conciliacao import Conciliacao
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento


class Extrato:

    def __init__(self, mes: int, ano: int, fechamentos: list[Fechamento]) -> None:
        if isinstance(mes, bool) or not isinstance(mes, int) or not 1 <= mes <= 12:
            raise ValueError(f"Mês inválido: {mes!r}. Deve ser um inteiro entre 1 e 12")
        if isinstance(ano, bool) or not isinstance(ano, int) or ano < 1:
            raise ValueError(f"Ano inválido: {ano!r}. Deve ser um inteiro positivo")
        for fechamento in fechamentos:
            if not isinstance(fechamento, Fechamento):
                raise ValueError("A lista de fechamentos só pode conter objetos Fechamento")
        self._mes = mes
        self._ano = ano
        self._fechamentos = list(fechamentos)

    @property
    def mes(self) -> int:
        return self._mes

    @property
    def ano(self) -> int:
        return self._ano

    @property
    def periodo(self) -> str:
        return f"{self._mes:02d}/{self._ano}"

    @property
    def fechamentos(self) -> list[Fechamento]:
        return list(self._fechamentos)

    @property
    def lancamentos(self) -> list[Lancamento]:
        """Lançamentos do mês/ano, sem repetir o mesmo objeto vindo de dois fechamentos."""
        resultado: list[Lancamento] = []
        vistos: set[int] = set()
        for fechamento in self._fechamentos:
            for lancamento in fechamento.lancamentos:
                if id(lancamento) in vistos or not self._no_periodo(lancamento):
                    continue
                vistos.add(id(lancamento))
                resultado.append(lancamento)
        return resultado

    def _no_periodo(self, lancamento: Lancamento) -> bool:
        return lancamento.data.month == self._mes and lancamento.data.year == self._ano

    def total_lancamentos(self) -> int:
        return len(self.lancamentos)

    def total_debitos(self) -> float:
        return round(sum(l.valor for l in self.lancamentos if l.eh_debito()), 2)

    def total_creditos(self) -> float:
        return round(sum(l.valor for l in self.lancamentos if l.eh_credito()), 2)

    def saldo_final(self) -> float:
        return round(self.total_creditos() - self.total_debitos(), 2)

    def conciliacao(self) -> Conciliacao:
        lancamentos = self.lancamentos
        debitos = [l for l in lancamentos if l.eh_debito()]
        creditos = [l for l in lancamentos if l.eh_credito()]
        return Conciliacao(debitos, creditos)

    def possui_conciliacao_pendente(self) -> bool:
        return not self.conciliacao().esta_conciliada()

    def resumo(self) -> dict:
        return {
            "periodo": self.periodo,
            "total_lancamentos": self.total_lancamentos(),
            "total_debitos": self.total_debitos(),
            "total_creditos": self.total_creditos(),
            "saldo_final": self.saldo_final(),
            "conciliacao_pendente": self.possui_conciliacao_pendente(),
        }

    def __repr__(self) -> str:
        return f"Extrato({self.periodo}, {len(self._fechamentos)} fechamentos)"
