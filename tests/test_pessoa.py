from financas.pessoa import Pessoa


class TestPessoa:

    def test_cria_pessoa_com_nome_e_email(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        assert p.nome == "Daniel"
        assert p.email == "daniel@email.com"

    def test_pessoa_sem_orcamento(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        assert p.possui_orcamento() is False

    def test_pessoa_sem_renda_inicial(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        assert p.renda_total == 0.0

    def test_receber_bolsa(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        p.receber_bolsa(700.0)
        assert p.renda_total == 700.0

    def test_receber_bolsa_invalida(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        try:
            p.receber_bolsa(-100)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_dar_aula_padrao_100_reais_hora_e_3h30(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        valor = p.dar_aula()
        assert valor == 350.0
        assert p.renda_total == 350.0

    def test_dar_multiplas_aulas_acumula_renda(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        p.dar_aula()
        p.dar_aula()
        assert p.renda_total == 700.0

    def test_dar_aula_horas_invalidas(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        try:
            p.dar_aula(horas=0)
            assert False, "Deveria ter lançado exceção"
        except ValueError:
            pass

    def test_saldo_sem_orcamento(self) -> None:
        p = Pessoa("Daniel", "daniel@email.com")
        p.receber_bolsa(700.0)
        assert p.saldo() == 700.0
