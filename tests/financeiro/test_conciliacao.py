import re
from datetime import date

import pytest
from financeiro.categoria import Categoria
from financeiro.conciliacao import Conciliacao
from financeiro.conta import Conta
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento
from financeiro.transferencia import Transferencia


class TestConciliacao:

    def setup_method(self) -> None:
        moradia = Categoria("Moradia")
        renda = Categoria("Renda")
        dia = date(2026, 11, 5)
        self.aluguel = Lancamento("Aluguel", 100.0, dia, moradia, Lancamento.DEBITO)
        self.luz = Lancamento("Luz", 50.0, dia, moradia, Lancamento.DEBITO)
        self.bolsa = Lancamento("Bolsa", 100.0, dia, renda, Lancamento.CREDITO)
        self.aulas = Lancamento("Aulas", 50.0, dia, renda, Lancamento.CREDITO)

    # --- batendo ---

    def test_conciliacao_batendo(self) -> None:
        conc = Conciliacao([self.aluguel, self.luz], [self.bolsa, self.aulas])
        assert conc.total_debitos() == 150.0
        assert conc.total_creditos() == 150.0
        assert conc.diferenca() == 0.0
        assert conc.esta_conciliada() is True

    def test_validar_batendo_nao_lanca_erro(self) -> None:
        conc = Conciliacao([self.aluguel, self.luz], [self.bolsa, self.aulas])
        conc.validar()

    def test_tolerancia_de_centavos(self) -> None:
        cat = Categoria("Teste")
        dia = date(2026, 11, 5)
        d1 = Lancamento("A", 0.1, dia, cat, Lancamento.DEBITO)
        d2 = Lancamento("B", 0.2, dia, cat, Lancamento.DEBITO)
        c1 = Lancamento("C", 0.3, dia, cat, Lancamento.CREDITO)
        conc = Conciliacao([d1, d2], [c1])  # 0.1 + 0.2 != 0.3 em float puro
        assert conc.esta_conciliada() is True

    # --- não batendo ---

    def test_conciliacao_nao_batendo(self) -> None:
        conc = Conciliacao([self.aluguel, self.luz], [self.bolsa])
        assert conc.diferenca() == 50.0
        assert conc.esta_conciliada() is False

    def test_validar_nao_batendo_mensagem(self) -> None:
        conc = Conciliacao([self.aluguel, self.luz], [self.bolsa])
        mensagem = (
            "Conciliação falhou: débitos R$ 150.00 ≠ créditos R$ 100.00 "
            "(diferença R$ 50.00)"
        )
        with pytest.raises(ValueError, match=re.escape(mensagem)):
            conc.validar()

    def test_creditos_maiores_que_debitos(self) -> None:
        conc = Conciliacao([self.aluguel], [self.bolsa, self.aulas])
        assert conc.diferenca() == -50.0
        assert conc.esta_conciliada() is False
        with pytest.raises(ValueError, match=re.escape("(diferença R$ 50.00)")):
            conc.validar()

    def test_diferenca_de_um_centavo_nao_concilia(self) -> None:
        cat = Categoria("Teste")
        dia = date(2026, 11, 5)
        d = Lancamento("A", 10.01, dia, cat, Lancamento.DEBITO)
        c = Lancamento("B", 10.00, dia, cat, Lancamento.CREDITO)
        conc = Conciliacao([d], [c])
        assert conc.esta_conciliada() is False
        with pytest.raises(ValueError, match=re.escape("diferença R$ 0.01")):
            conc.validar()

    # --- listas vazias ---

    def test_listas_vazias_conciliam(self) -> None:
        conc = Conciliacao([], [])
        assert conc.total_debitos() == 0.0
        assert conc.total_creditos() == 0.0
        assert conc.diferenca() == 0.0
        assert conc.esta_conciliada() is True
        conc.validar()

    def test_so_debitos_nao_concilia(self) -> None:
        conc = Conciliacao([self.aluguel], [])
        assert conc.esta_conciliada() is False
        with pytest.raises(ValueError, match="Conciliação falhou"):
            conc.validar()

    def test_so_creditos_nao_concilia(self) -> None:
        conc = Conciliacao([], [self.bolsa])
        assert conc.esta_conciliada() is False

    # --- tipo errado na lista ---

    def test_credito_na_lista_de_debitos(self) -> None:
        with pytest.raises(ValueError, match="lista de debitos"):
            Conciliacao([self.aluguel, self.bolsa], [])

    def test_debito_na_lista_de_creditos(self) -> None:
        with pytest.raises(ValueError, match="lista de creditos"):
            Conciliacao([], [self.bolsa, self.luz])

    def test_objeto_que_nao_e_lancamento(self) -> None:
        with pytest.raises(ValueError, match="Lancamento"):
            Conciliacao([100.0], [])

    # --- cópia das listas ---

    def test_listas_expostas_sao_copias(self) -> None:
        conc = Conciliacao([self.aluguel], [self.bolsa])
        conc.debitos.append(self.luz)
        assert conc.debitos == [self.aluguel]
        assert conc.total_debitos() == 100.0

    def test_alterar_lista_original_nao_afeta(self) -> None:
        debitos = [self.aluguel]
        conc = Conciliacao(debitos, [self.bolsa])
        debitos.append(self.luz)
        assert conc.total_debitos() == 100.0

    # --- de_fechamento ---

    # A conciliação de um Fechamento considera SÓ transferências (débito numa conta,
    # crédito em outra). Receitas e despesas comuns ficam de fora.

    def test_de_fechamento_separa_transferencias_por_tipo(self) -> None:
        t = Transferencia(Conta("A", 1000.0), Conta("B"), 100.0, date(2026, 11, 5), Categoria("T"))
        fech = Fechamento()
        fech.adicionar_transferencia(t)
        conc = Conciliacao.de_fechamento(fech)
        assert conc.debitos == [t.debito]
        assert conc.creditos == [t.credito]
        assert conc.esta_conciliada() is True

    def test_de_fechamento_ignora_receitas_e_despesas_comuns(self) -> None:
        fech = Fechamento([self.aluguel, self.luz, self.bolsa])  # 150 débitos x 100 créditos
        conc = Conciliacao.de_fechamento(fech)
        assert conc.debitos == [] and conc.creditos == []
        assert conc.esta_conciliada() is True

    def test_de_fechamento_misto_so_conta_a_transferencia(self) -> None:
        t = Transferencia(Conta("A", 1000.0), Conta("B"), 70.0, date(2026, 11, 5), Categoria("T"))
        fech = Fechamento([self.aluguel, self.bolsa])
        fech.adicionar_transferencia(t)
        conc = Conciliacao.de_fechamento(fech)
        assert conc.total_debitos() == conc.total_creditos() == 70.0

    def test_de_fechamento_transferencia_pela_metade_nao_bate(self) -> None:
        # só um lado no fechamento (adicionado direto, sem adicionar_transferencia)
        t = Transferencia(Conta("A", 1000.0), Conta("B"), 70.0, date(2026, 11, 5), Categoria("T"))
        fech = Fechamento([t.debito])
        conc = Conciliacao.de_fechamento(fech)
        assert conc.esta_conciliada() is False
        assert conc.diferenca() == 70.0

    def test_de_fechamento_vazio(self) -> None:
        conc = Conciliacao.de_fechamento(Fechamento())
        assert conc.esta_conciliada() is True

    def test_de_fechamento_com_objeto_invalido(self) -> None:
        with pytest.raises(ValueError, match="Fechamento"):
            Conciliacao.de_fechamento([self.aluguel])
