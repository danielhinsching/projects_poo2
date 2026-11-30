import re
from datetime import date

import pytest
from financeiro.categoria import Categoria
from financeiro.conciliacao import Conciliacao
from financeiro.conta import Conta
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento
from financeiro.transferencia import Transferencia


class TestTransferencia:

    def setup_method(self) -> None:
        self.origem = Conta("Corrente", 1000.0)
        self.destino = Conta("Poupança", 200.0)
        self.categoria = Categoria("Transferências")
        self.data = date(2026, 11, 10)

    def _criar(self, valor: float = 300.0) -> Transferencia:
        return Transferencia(self.origem, self.destino, valor, self.data, self.categoria)

    # --- criação ---

    def test_cria_o_par_de_lancamentos(self) -> None:
        t = self._criar()
        assert t.debito.tipo == Lancamento.DEBITO
        assert t.credito.tipo == Lancamento.CREDITO
        assert t.debito.conta is self.origem
        assert t.credito.conta is self.destino
        assert t.debito.valor == t.credito.valor == 300.0
        assert t.debito.data == t.credito.data == self.data

    def test_properties(self) -> None:
        t = self._criar()
        assert (t.origem, t.destino, t.valor, t.data) == (
            self.origem, self.destino, 300.0, self.data
        )
        assert t.lancamentos == (t.debito, t.credito)

    def test_descricao_padrao_e_personalizada(self) -> None:
        assert self._criar().debito.descricao == "Transferência"
        t = Transferencia(
            self.origem, self.destino, 10.0, self.data, self.categoria, "Reserva"
        )
        assert t.credito.descricao == "Reserva"

    def test_lancamentos_sabem_que_sao_transferencia(self) -> None:
        t = self._criar()
        for lancamento in t.lancamentos:
            assert lancamento.eh_transferencia() is True
            assert lancamento.transferencia is t

    def test_lancamento_comum_nao_e_transferencia(self) -> None:
        comum = Lancamento("Mercado", 50.0, self.data, self.categoria, Lancamento.DEBITO)
        assert comum.eh_transferencia() is False
        assert comum.transferencia is None

    def test_properties_sao_somente_leitura(self) -> None:
        t = self._criar()
        with pytest.raises(AttributeError):
            t.valor = 1.0
        with pytest.raises(AttributeError):
            t.debito = None
        with pytest.raises(AttributeError):
            t.debito.transferencia = None

    # --- validações ---

    def test_mesma_conta_na_origem_e_no_destino(self) -> None:
        with pytest.raises(ValueError, match="Origem e destino devem ser contas diferentes"):
            Transferencia(self.origem, self.origem, 10.0, self.data, self.categoria)

    def test_origem_ou_destino_invalidos(self) -> None:
        with pytest.raises(ValueError, match="Conta"):
            Transferencia("Corrente", self.destino, 10.0, self.data, self.categoria)
        with pytest.raises(ValueError, match="Conta"):
            Transferencia(self.origem, None, 10.0, self.data, self.categoria)

    @pytest.mark.parametrize("valor", [0, -5.0, float("nan"), float("inf"), "10", True])
    def test_valor_invalido(self, valor: object) -> None:
        with pytest.raises(ValueError, match="Valor da transferência"):
            Transferencia(self.origem, self.destino, valor, self.data, self.categoria)

    def test_data_e_categoria_invalidas_sao_recusadas(self) -> None:
        with pytest.raises(ValueError, match="Data"):
            Transferencia(self.origem, self.destino, 10.0, "2026-11-10", self.categoria)
        with pytest.raises(ValueError, match="Categoria"):
            Transferencia(self.origem, self.destino, 10.0, self.data, "x")
