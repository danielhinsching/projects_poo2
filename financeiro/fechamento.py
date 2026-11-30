from financeiro.conta import Conta
from financeiro.lancamento import Lancamento
from financeiro.transferencia import Transferencia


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

    def adicionar_transferencia(self, transferencia: Transferencia) -> None:
        """Adiciona os dois lados da transferência juntos (ou nenhum)."""
        self._verificar_aberto()
        if not isinstance(transferencia, Transferencia):
            raise ValueError("Só é possível adicionar objetos Transferencia")
        if any(self._contem(l) for l in transferencia.lancamentos):
            raise ValueError("Transferência já está neste fechamento")
        for lancamento in transferencia.lancamentos:
            self._lancamentos.append(lancamento)

    def remover(self, lancamento: Lancamento) -> None:
        """Remove o lançamento; se for de uma transferência, remove o par inteiro."""
        self._verificar_aberto()
        if not self._contem(lancamento):
            raise ValueError("Lançamento não encontrado neste fechamento")
        alvos = (
            lancamento.transferencia.lancamentos if lancamento.eh_transferencia()
            else (lancamento,)
        )
        self._lancamentos = [
            item for item in self._lancamentos if not any(item is alvo for alvo in alvos)
        ]

    def _contem(self, lancamento: Lancamento) -> bool:
        return any(item is lancamento for item in self._lancamentos)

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
