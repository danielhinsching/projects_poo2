class Pessoa:

    def __init__(self, nome: str, email: str) -> None:
        self.nome = nome
        self.email = email
        self.orcamento: "Orcamento | None" = None
        self._renda_total: float = 0.0

    def possui_orcamento(self) -> bool:
        return self.orcamento is not None

    @property
    def renda_total(self) -> float:
        return self._renda_total

    def receber_bolsa(self, valor: float) -> None:
        if valor <= 0:
            raise ValueError("Valor da bolsa deve ser positivo")
        self._renda_total += valor

    def dar_aula(self, horas: float = 3.5, valor_hora: float = 100.0) -> float:
        if horas <= 0:
            raise ValueError("Horas devem ser positivas")
        if valor_hora <= 0:
            raise ValueError("Valor da hora deve ser positivo")
        valor_recebido = horas * valor_hora
        self._renda_total += valor_recebido
        return valor_recebido

    def saldo(self) -> float:
        gasto_total = self.orcamento.calcular_total() if self.orcamento else 0.0
        return self._renda_total - gasto_total


if __name__ == "__main__":
    p = Pessoa("Daniel", "daniel@email.com")
    print(f"Pessoa: {p.nome}, Email: {p.email}")
    print(f"Possui orcamento: {p.possui_orcamento()}")

    p.receber_bolsa(700.0)
    p.dar_aula()
    print(f"Renda total: R$ {p.renda_total:.2f}")
