from financeiro.conta import Conta
from financeiro.lancamento import Lancamento


class Fechamento:

    def __init__(self, lancamentos: list[Lancamento] | None = None) -> None:
        self._lancamentos: list[Lancamento] = []
        self._fechado = False
        for lancamento in lancamentos or []:
            self.adicionar(lancamento)

    @property
    def lancamentos(self) -> list[Lancamento]:
        return list(self._lancamentos)

    @property
    def fechado(self) -> bool:
        return self._fechado

    def adicionar(self, lancamento: Lancamento) -> None:
        self._verificar_aberto()
        if not isinstance(lancamento, Lancamento):
            raise ValueError("Só é possível adicionar objetos Lancamento")
        if any(item is lancamento for item in self._lancamentos):
            raise ValueError("Lançamento já está neste fechamento")
        self._lancamentos.append(lancamento)

    def remover(self, lancamento: Lancamento) -> None:
        self._verificar_aberto()
        for indice, item in enumerate(self._lancamentos):
            if item is lancamento:
                del self._lancamentos[indice]
                return
        raise ValueError("Lançamento não encontrado neste fechamento")

    def quantidade(self) -> int:
        return len(self._lancamentos)

    def total_debitos(self) -> float:
        return round(sum(l.valor for l in self._lancamentos if l.eh_debito()), 2)

    def total_creditos(self) -> float:
        return round(sum(l.valor for l in self._lancamentos if l.eh_credito()), 2)

    def saldo(self) -> float:
        return round(self.total_creditos() - self.total_debitos(), 2)

    def saldo_por_conta(self) -> dict[Conta, float]:
        """Efeito do período em cada conta (créditos − débitos), sem aplicar nada."""
        efeito: dict[Conta, float] = {}
        for lancamento in self._lancamentos:
            conta = lancamento.conta
            if conta is not None:
                efeito[conta] = round(efeito.get(conta, 0.0) + lancamento.valor_com_sinal(), 2)
        return efeito

    def fechar(self) -> None:
        if self._fechado:
            raise ValueError("Fechamento já foi fechado")
        for lancamento in self._lancamentos:
            if lancamento.travado:
                continue  # já foi aplicado por outro fechamento: não duplica o efeito
            lancamento.travar()
            conta = lancamento.conta
            if conta is None:
                continue
            if lancamento.eh_debito():
                conta.debitar(lancamento.valor)
            else:
                conta.creditar(lancamento.valor)
        self._fechado = True

    def _verificar_aberto(self) -> None:
        if self._fechado:
            raise ValueError("Fechamento já está fechado; não é possível alterar lançamentos")

    def __repr__(self) -> str:
        estado = "fechado" if self._fechado else "aberto"
        return f"Fechamento({self.quantidade()} lançamentos, {estado})"
