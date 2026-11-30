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

    # --- no Fechamento ---

    def test_adicionar_transferencia_adiciona_os_dois_lados(self) -> None:
        t = self._criar()
        fech = Fechamento()
        fech.adicionar_transferencia(t)
        assert fech.quantidade() == 2
        assert fech.lancamentos == [t.debito, t.credito]

    def test_adicionar_transferencia_duplicada(self) -> None:
        t = self._criar()
        fech = Fechamento()
        fech.adicionar_transferencia(t)
        with pytest.raises(ValueError, match="já está"):
            fech.adicionar_transferencia(t)
        assert fech.quantidade() == 2

    def test_adicionar_transferencia_invalida(self) -> None:
        with pytest.raises(ValueError, match="Transferencia"):
            Fechamento().adicionar_transferencia("x")

    def test_adicionar_transferencia_em_fechamento_fechado(self) -> None:
        fech = Fechamento()
        fech.fechar()
        with pytest.raises(ValueError, match="fechado"):
            fech.adicionar_transferencia(self._criar())

    @pytest.mark.parametrize("lado", ["debito", "credito"])
    def test_remover_um_lado_remove_os_dois(self, lado: str) -> None:
        t = self._criar()
        fech = Fechamento()
        fech.adicionar_transferencia(t)
        fech.remover(getattr(t, lado))
        assert fech.quantidade() == 0

    def test_remover_transferencia_preserva_os_outros_lancamentos(self) -> None:
        t = self._criar()
        mercado = Lancamento("Mercado", 50.0, self.data, self.categoria, Lancamento.DEBITO)
        fech = Fechamento([mercado])
        fech.adicionar_transferencia(t)
        fech.remover(t.credito)
        assert fech.lancamentos == [mercado]

    def test_remover_lancamento_comum_nao_afeta_transferencia(self) -> None:
        t = self._criar()
        mercado = Lancamento("Mercado", 50.0, self.data, self.categoria, Lancamento.DEBITO)
        fech = Fechamento([mercado])
        fech.adicionar_transferencia(t)
        fech.remover(mercado)
        assert fech.lancamentos == [t.debito, t.credito]

    def test_remover_transferencia_que_nao_esta_no_fechamento(self) -> None:
        with pytest.raises(ValueError, match="não encontrado"):
            Fechamento().remover(self._criar().debito)

    def test_fechar_move_o_dinheiro_entre_as_contas(self) -> None:
        total_antes = self.origem.saldo + self.destino.saldo
        fech = Fechamento()
        fech.adicionar_transferencia(self._criar(300.0))
        assert fech.saldo_por_conta() == {self.origem: -300.0, self.destino: 300.0}
        assert (self.origem.saldo, self.destino.saldo) == (1000.0, 200.0)

        fech.fechar()
        assert self.origem.saldo == 700.0
        assert self.destino.saldo == 500.0
        assert self.origem.saldo + self.destino.saldo == total_antes

    def test_transferencia_fechada_nao_pode_ser_editada(self) -> None:
        t = self._criar()
        fech = Fechamento()
        fech.adicionar_transferencia(t)
        fech.fechar()
        with pytest.raises(ValueError, match="período fechado"):
            t.debito.valor = 1.0

    # --- conciliação ---

    def test_fechamento_so_com_receitas_e_despesas_fica_conciliado(self) -> None:
        fech = Fechamento([
            Lancamento("Salário", 1000.0, self.data, self.categoria, Lancamento.CREDITO),
            Lancamento("Aluguel", 400.0, self.data, self.categoria, Lancamento.DEBITO),
        ])
        assert Conciliacao.de_fechamento(fech).esta_conciliada() is True
        Conciliacao.de_fechamento(fech).validar()  # não lança erro

    def test_fechamento_com_transferencia_fica_conciliado(self) -> None:
        fech = Fechamento([
            Lancamento("Salário", 1000.0, self.data, self.categoria, Lancamento.CREDITO),
        ])
        fech.adicionar_transferencia(self._criar(300.0))
        conc = Conciliacao.de_fechamento(fech)
        assert conc.total_debitos() == conc.total_creditos() == 300.0
        assert conc.esta_conciliada() is True
        conc.validar()

    def test_transferencia_incompleta_nao_concilia(self) -> None:
        t = self._criar(300.0)
        fech = Fechamento([t.debito])
        mensagem = "Conciliação falhou: débitos R$ 300.00 ≠ créditos R$ 0.00 (diferença R$ 300.00)"
        with pytest.raises(ValueError, match=re.escape(mensagem)):
            Conciliacao.de_fechamento(fech).validar()

    # --- saldo suficiente na origem ---

    def test_nao_transfere_mais_do_que_o_saldo(self) -> None:
        fech = Fechamento()
        with pytest.raises(ValueError, match="Saldo insuficiente na conta 'Corrente'"):
            fech.adicionar_transferencia(self._criar(1000.01))
        assert fech.quantidade() == 0

    def test_mensagem_mostra_disponivel_e_valor(self) -> None:
        with pytest.raises(ValueError, match=re.escape("disponível R$ 1000.00, transferência de R$ 1500.00")):
            Fechamento().adicionar_transferencia(self._criar(1500.0))

    def test_transfere_exatamente_o_saldo(self) -> None:
        fech = Fechamento()
        fech.adicionar_transferencia(self._criar(1000.0))
        fech.fechar()
        assert (self.origem.saldo, self.destino.saldo) == (0.0, 1200.0)

    def test_conta_sem_saldo_nao_transfere(self) -> None:
        vazia = Conta("Vazia")
        t = Transferencia(vazia, self.destino, 1.0, self.data, self.categoria)
        with pytest.raises(ValueError, match="Saldo insuficiente"):
            Fechamento().adicionar_transferencia(t)

    def test_transferencias_do_mesmo_periodo_somam_o_que_ja_saiu(self) -> None:
        fech = Fechamento()
        fech.adicionar_transferencia(self._criar(700.0))
        with pytest.raises(ValueError, match=r"disponível R\$ 300.00"):
            fech.adicionar_transferencia(self._criar(400.0))
        fech.adicionar_transferencia(self._criar(300.0))
        assert fech.quantidade() == 4

    def test_credito_do_proprio_periodo_conta_como_saldo(self) -> None:
        fech = Fechamento([
            Lancamento("Salário", 500.0, self.data, self.categoria, Lancamento.CREDITO, self.origem)
        ])
        fech.adicionar_transferencia(self._criar(1400.0))  # 1000 + 500 de crédito pendente
        with pytest.raises(ValueError, match="Saldo insuficiente"):
            fech.adicionar_transferencia(self._criar(200.0))

    def test_saldo_so_e_liberado_depois_de_fechar_o_periodo_anterior(self) -> None:
        primeiro = Fechamento()
        primeiro.adicionar_transferencia(self._criar(1000.0))
        primeiro.fechar()
        with pytest.raises(ValueError, match="Saldo insuficiente"):
            Fechamento().adicionar_transferencia(self._criar(1.0))

    def test_nao_fecha_se_remover_o_credito_que_sustentava_a_transferencia(self) -> None:
        salario = Lancamento(
            "Salário", 500.0, self.data, self.categoria, Lancamento.CREDITO, self.origem
        )
        fech = Fechamento([salario])
        fech.adicionar_transferencia(self._criar(1400.0))
        fech.remover(salario)
        with pytest.raises(ValueError, match=r"ficaria com R\$ -400.00"):
            fech.fechar()
        assert fech.fechado is False
        assert self.origem.saldo == 1000.0
        assert not any(l.travado for l in fech.lancamentos)
