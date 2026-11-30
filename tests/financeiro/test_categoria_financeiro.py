import pytest
from financeiro.categoria import Categoria


class TestCategoriaFinanceiro:

    def test_cria_categoria_com_nome(self) -> None:
        cat = Categoria("Moradia")
        assert cat.nome == "Moradia"

    def test_remove_espacos_das_pontas(self) -> None:
        cat = Categoria("  Lazer  ")
        assert cat.nome == "Lazer"

    def test_alterar_nome(self) -> None:
        cat = Categoria("Moradia")
        cat.nome = "Casa"
        assert cat.nome == "Casa"

    def test_nome_vazio(self) -> None:
        with pytest.raises(ValueError, match="não pode ser vazio"):
            Categoria("")

    def test_nome_so_espacos(self) -> None:
        with pytest.raises(ValueError):
            Categoria("   ")

    def test_setter_rejeita_nome_vazio(self) -> None:
        cat = Categoria("Moradia")
        with pytest.raises(ValueError):
            cat.nome = ""
        assert cat.nome == "Moradia"
