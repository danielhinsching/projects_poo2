from datetime import date

import pytest
from financeiro.categoria import Categoria
from financeiro.extrato import Extrato
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento


class TestExtrato:

    def setup_method(self) -> None:
        moradia = Categoria("Moradia")
        renda = Categoria("Renda")
        lazer = Categoria("Lazer")
        nov = date(2026, 11, 5)
        self.aluguel = Lancamento("Aluguel", 900.0, nov, moradia, Lancamento.DEBITO)
        self.bolsa = Lancamento("Bolsa", 700.0, date(2026, 11, 10), renda, Lancamento.CREDITO)
        self.aulas = Lancamento("Aulas", 200.0, date(2026, 11, 30), renda, Lancamento.CREDITO)
        self.cinema = Lancamento("Cinema", 40.0, date(2026, 11, 1), lazer, Lancamento.DEBITO)
        # fora de novembro/2026
        self.out = Lancamento("Show", 150.0, date(2026, 10, 31), lazer, Lancamento.DEBITO)
        self.dez = Lancamento("Bolsa dez", 700.0, date(2026, 12, 1), renda, Lancamento.CREDITO)
        self.nov_ano_passado = Lancamento(
            "Aluguel 2025", 850.0, date(2025, 11, 5), moradia, Lancamento.DEBITO
        )

    # --- validação ---

    def test_mes_zero(self) -> None:
        with pytest.raises(ValueError, match="Mês inválido"):
            Extrato(0, 2026, [])

    def test_mes_treze(self) -> None:
        with pytest.raises(ValueError, match="Mês inválido"):
            Extrato(13, 2026, [])

    def test_mes_nao_inteiro(self) -> None:
        with pytest.raises(ValueError, match="Mês inválido"):
            Extrato("11", 2026, [])

    def test_ano_invalido(self) -> None:
        with pytest.raises(ValueError, match="Ano inválido"):
            Extrato(11, 0, [])

    def test_fechamento_invalido(self) -> None:
        with pytest.raises(ValueError, match="Fechamento"):
            Extrato(11, 2026, [self.aluguel])

    def test_meses_limite_sao_validos(self) -> None:
        assert Extrato(1, 2026, []).periodo == "01/2026"
        assert Extrato(12, 2026, []).periodo == "12/2026"

    # --- filtro por mês ---

    def test_filtra_lancamentos_do_mes(self) -> None:
        fech = Fechamento([self.out, self.aluguel, self.bolsa, self.dez])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.lancamentos == [self.aluguel, self.bolsa]
        assert extrato.total_lancamentos() == 2

    def test_mesmo_mes_de_outro_ano_fica_fora(self) -> None:
        fech = Fechamento([self.aluguel, self.nov_ano_passado])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.lancamentos == [self.aluguel]

    def test_primeiro_e_ultimo_dia_do_mes_entram(self) -> None:
        fech = Fechamento([self.cinema, self.aulas])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.total_lancamentos() == 2

    def test_totais_ignoram_fora_do_periodo(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa, self.out, self.dez])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.total_debitos() == 900.0
        assert extrato.total_creditos() == 700.0
        assert extrato.saldo_final() == -200.0

    # --- vários fechamentos ---

    def test_varios_fechamentos(self) -> None:
        f1 = Fechamento([self.aluguel, self.bolsa])
        f2 = Fechamento([self.aulas, self.cinema, self.dez])
        extrato = Extrato(11, 2026, [f1, f2])
        assert extrato.total_lancamentos() == 4
        assert extrato.total_debitos() == 940.0
        assert extrato.total_creditos() == 900.0
        assert extrato.saldo_final() == -40.0

    def test_mesmo_lancamento_em_dois_fechamentos_conta_uma_vez(self) -> None:
        f1 = Fechamento([self.aluguel])
        f2 = Fechamento([self.aluguel, self.bolsa])
        extrato = Extrato(11, 2026, [f1, f2])
        assert extrato.total_lancamentos() == 2
        assert extrato.total_debitos() == 900.0

    def test_fechamentos_expostos_sao_copia(self) -> None:
        f1 = Fechamento([self.aluguel])
        extrato = Extrato(11, 2026, [f1])
        extrato.fechamentos.append(Fechamento([self.bolsa]))
        assert extrato.total_lancamentos() == 1

    def test_alterar_lista_original_nao_afeta(self) -> None:
        fechamentos = [Fechamento([self.aluguel])]
        extrato = Extrato(11, 2026, fechamentos)
        fechamentos.append(Fechamento([self.bolsa]))
        assert extrato.total_lancamentos() == 1

    # --- período sem lançamentos ---

    def test_sem_fechamentos(self) -> None:
        extrato = Extrato(11, 2026, [])
        assert extrato.total_lancamentos() == 0
        assert extrato.total_debitos() == 0.0
        assert extrato.total_creditos() == 0.0
        assert extrato.saldo_final() == 0.0
        assert extrato.possui_conciliacao_pendente() is False

    def test_fechamentos_sem_lancamentos_no_mes(self) -> None:
        fech = Fechamento([self.out, self.dez])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.resumo() == {
            "periodo": "11/2026",
            "total_lancamentos": 0,
            "total_debitos": 0.0,
            "total_creditos": 0.0,
            "saldo_final": 0.0,
            "conciliacao_pendente": False,
        }

    # --- conciliação ---

    def test_pendencia_detectada(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.possui_conciliacao_pendente() is True
        with pytest.raises(ValueError, match="Conciliação falhou"):
            extrato.conciliacao().validar()

    def test_sem_pendencia_quando_bate(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa, self.aulas])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.possui_conciliacao_pendente() is False

    def test_conciliacao_considera_so_o_periodo(self) -> None:
        # dentro do mês bate (900 x 900); o lançamento de outubro não pode gerar pendência
        fech = Fechamento([self.aluguel, self.bolsa, self.aulas, self.out])
        extrato = Extrato(11, 2026, [fech])
        assert extrato.possui_conciliacao_pendente() is False

    # --- resumo ---

    def test_resumo(self) -> None:
        f1 = Fechamento([self.aluguel, self.bolsa])
        f2 = Fechamento([self.aulas, self.cinema])
        extrato = Extrato(11, 2026, [f1, f2])
        assert extrato.resumo() == {
            "periodo": "11/2026",
            "total_lancamentos": 4,
            "total_debitos": 940.0,
            "total_creditos": 900.0,
            "saldo_final": -40.0,
            "conciliacao_pendente": True,
        }

    def test_periodo_com_mes_de_um_digito(self) -> None:
        assert Extrato(3, 2026, []).resumo()["periodo"] == "03/2026"
