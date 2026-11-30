class Conta:

    def __init__(self, nome: str, saldo: float = 0.0) -> None:
        self.nome = nome
        self._saldo = float(saldo)

    @property
    def nome(self) -> str:
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("Nome da conta não pode ser vazio")
        self._nome = valor.strip()

    @property
    def saldo(self) -> float:
        return self._saldo

    def creditar(self, valor: float) -> None:
        self._validar_valor(valor)
        self._saldo += valor

    def debitar(self, valor: float) -> None:
        self._validar_valor(valor)
        self._saldo -= valor

    @staticmethod
    def _validar_valor(valor: float) -> None:
        if valor <= 0:
            raise ValueError("Valor deve ser positivo")

    def __repr__(self) -> str:
        return f"Conta({self._nome!r}, saldo={self._saldo:.2f})"
