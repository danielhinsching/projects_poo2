from datetime import date

import pytest
from financeiro.categoria import Categoria
from financeiro.conta import Conta
from financeiro.fechamento import Fechamento
from financeiro.lancamento import Lancamento


class TestFechamento:

    def setup_method(self) -> None:
        moradia = Categoria("Moradia")
        renda = Categoria("Renda")
        mercado = Categoria("Mercado")
        dia = date(2026, 11, 5)
        self.aluguel = Lancamento("Aluguel", 900.0, dia, moradia, Lancamento.DEBITO)
        self.compras = Lancamento("Compras", 350.5, dia, mercado, Lancamento.DEBITO)
        self.bolsa = Lancamento("Bolsa", 700.0, dia, renda, Lancamento.CREDITO)
        self.aulas = Lancamento("Aulas", 800.0, dia, renda, Lancamento.CREDITO)

    # --- vazio ---

    def test_fechamento_vazio_e_valido(self) -> None:
        fech = Fechamento()
        assert fech.quantidade() == 0
        assert fech.lancamentos == []
        assert fech.fechado is False

    def test_fechamento_vazio_totais_zero(self) -> None:
        fech = Fechamento()
        assert fech.total_debitos() == 0.0
        assert fech.total_creditos() == 0.0
        assert fech.saldo() == 0.0

    def test_lista_vazia_no_construtor(self) -> None:
        fech = Fechamento([])
        assert fech.quantidade() == 0

    def test_fechamento_vazio_pode_ser_fechado(self) -> None:
        fech = Fechamento()
        fech.fechar()
        assert fech.fechado is True

    # --- construção e adição ---

    def test_cria_com_lista_de_lancamentos(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        assert fech.quantidade() == 2
        assert fech.lancamentos == [self.aluguel, self.bolsa]

    def test_adicionar(self) -> None:
        fech = Fechamento()
        fech.adicionar(self.aluguel)
        assert fech.quantidade() == 1

    def test_guarda_referencia_e_nao_copia(self) -> None:
        fech = Fechamento([self.aluguel])
        assert fech.lancamentos[0] is self.aluguel

    def test_adicionar_duplicado(self) -> None:
        fech = Fechamento([self.aluguel])
        with pytest.raises(ValueError, match="já está"):
            fech.adicionar(self.aluguel)
        assert fech.quantidade() == 1

    def test_duplicado_no_construtor(self) -> None:
        with pytest.raises(ValueError, match="já está"):
            Fechamento([self.aluguel, self.aluguel])

    def test_adicionar_objeto_que_nao_e_lancamento(self) -> None:
        fech = Fechamento()
        with pytest.raises(ValueError, match="Lancamento"):
            fech.adicionar("Aluguel")

    # --- remoção ---

    def test_remover(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        fech.remover(self.aluguel)
        assert fech.lancamentos == [self.bolsa]

    def test_remover_inexistente(self) -> None:
        fech = Fechamento([self.aluguel])
        with pytest.raises(ValueError, match="não encontrado"):
            fech.remover(self.bolsa)
        assert fech.quantidade() == 1

    # --- totais ---

    def test_totais(self) -> None:
        fech = Fechamento([self.aluguel, self.compras, self.bolsa, self.aulas])
        assert fech.quantidade() == 4
        assert fech.total_debitos() == 1250.5
        assert fech.total_creditos() == 1500.0
        assert fech.saldo() == 249.5

    def test_saldo_negativo(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        assert fech.saldo() == -200.0

    def test_totais_usam_valor_atual_do_lancamento(self) -> None:
        fech = Fechamento([self.aluguel])
        self.aluguel.valor = 1000.0
        assert fech.total_debitos() == 1000.0

    # --- cópia da lista ---

    def test_alterar_copia_nao_altera_interno(self) -> None:
        fech = Fechamento([self.aluguel])
        copia = fech.lancamentos
        copia.append(self.bolsa)
        copia.clear()
        assert fech.quantidade() == 1
        assert fech.lancamentos == [self.aluguel]

    def test_alterar_lista_original_nao_altera_interno(self) -> None:
        origem = [self.aluguel]
        fech = Fechamento(origem)
        origem.append(self.bolsa)
        assert fech.quantidade() == 1

    # --- após fechar ---

    def test_fechar(self) -> None:
        fech = Fechamento([self.aluguel])
        fech.fechar()
        assert fech.fechado is True

    def test_adicionar_apos_fechar(self) -> None:
        fech = Fechamento([self.aluguel])
        fech.fechar()
        with pytest.raises(ValueError, match="fechado"):
            fech.adicionar(self.bolsa)
        assert fech.quantidade() == 1

    def test_remover_apos_fechar(self) -> None:
        fech = Fechamento([self.aluguel])
        fech.fechar()
        with pytest.raises(ValueError, match="fechado"):
            fech.remover(self.aluguel)
        assert fech.quantidade() == 1

    def test_fechar_duas_vezes(self) -> None:
        fech = Fechamento()
        fech.fechar()
        with pytest.raises(ValueError, match="já foi fechado"):
            fech.fechar()

    def test_totais_continuam_disponiveis_apos_fechar(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        fech.fechar()
        assert fech.saldo() == -200.0

    def test_fechado_e_somente_leitura(self) -> None:
        fech = Fechamento()
        with pytest.raises(AttributeError):
            fech.fechado = True

    # --- travamento dos lançamentos ao fechar ---

    def test_fechar_trava_os_lancamentos(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        assert not self.aluguel.travado
        fech.fechar()
        assert self.aluguel.travado and self.bolsa.travado

    def test_editar_valor_depois_de_fechar_lanca_erro_e_total_nao_muda(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        fech.fechar()
        with pytest.raises(ValueError, match="período fechado"):
            self.aluguel.valor = 999.0
        assert fech.total_debitos() == 900.0
        assert fech.saldo() == -200.0

    def test_editar_descricao_depois_de_fechar_lanca_erro(self) -> None:
        fech = Fechamento([self.aluguel])
        fech.fechar()
        with pytest.raises(ValueError, match="período fechado"):
            self.aluguel.descricao = "Outro"
        assert self.aluguel.descricao == "Aluguel"

    def test_lancamento_continua_editavel_enquanto_aberto(self) -> None:
        fech = Fechamento([self.aluguel])
        self.aluguel.valor = 800.0
        assert fech.total_debitos() == 800.0

    # --- contas ---

    def _com_conta(self, conta: Conta) -> tuple[Lancamento, Lancamento]:
        dia = date(2026, 11, 5)
        renda, moradia = Categoria("Renda"), Categoria("Moradia")
        return (
            Lancamento("Bolsa", 700.0, dia, renda, Lancamento.CREDITO, conta),
            Lancamento("Aluguel", 300.0, dia, moradia, Lancamento.DEBITO, conta),
        )

    def test_saldo_da_conta_nao_muda_antes_de_fechar(self) -> None:
        conta = Conta("Nubank", 100.0)
        fech = Fechamento(list(self._com_conta(conta)))
        assert conta.saldo == 100.0
        assert fech.saldo_por_conta() == {conta: 400.0}
        assert conta.saldo == 100.0

    def test_fechar_aplica_creditos_e_debitos_na_conta(self) -> None:
        conta = Conta("Nubank", 100.0)
        fech = Fechamento(list(self._com_conta(conta)))
        fech.fechar()
        assert conta.saldo == 500.0

    def test_fechar_separa_por_conta(self) -> None:
        nubank, carteira = Conta("Nubank"), Conta("Carteira", 50.0)
        dia = date(2026, 11, 5)
        cat = Categoria("Geral")
        fech = Fechamento([
            Lancamento("Salário", 1000.0, dia, cat, Lancamento.CREDITO, nubank),
            Lancamento("Lanche", 20.0, dia, cat, Lancamento.DEBITO, carteira),
        ])
        fech.fechar()
        assert (nubank.saldo, carteira.saldo) == (1000.0, 30.0)

    def test_lancamento_sem_conta_nao_quebra_o_fechamento(self) -> None:
        fech = Fechamento([self.aluguel, self.bolsa])
        assert fech.saldo_por_conta() == {}
        fech.fechar()
        assert fech.fechado is True

    def test_fechar_duas_vezes_nao_aplica_duas_vezes(self) -> None:
        conta = Conta("Nubank")
        fech = Fechamento(list(self._com_conta(conta)))
        fech.fechar()
        with pytest.raises(ValueError):
            fech.fechar()
        assert conta.saldo == 400.0

    def test_lancamento_em_dois_fechamentos_so_afeta_a_conta_uma_vez(self) -> None:
        conta = Conta("Nubank")
        bolsa, _ = self._com_conta(conta)
        primeiro, segundo = Fechamento([bolsa]), Fechamento([bolsa])
        primeiro.fechar()
        segundo.fechar()
        assert conta.saldo == 700.0

    def test_fechamento_vazio_nao_altera_contas(self) -> None:
        Fechamento().fechar()
