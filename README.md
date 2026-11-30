# projects_poo2

Exercícios e projetos da disciplina **Programação Orientada a Objetos II**, seguindo o material de referência [eduardo-da-silva/poo2](https://github.com/eduardo-da-silva/poo2).

O repositório tem três pacotes Python independentes:

- **`ecommerce/`**: loja virtual (produto, carrinho, pedido, pagamento). Serve de referência de estilo para os demais.
- **`financas/`**: **Projeto Financeiro, Módulo 1 (legado, mantido só como histórico; o projeto atual é o `financeiro/`)**. Uma pessoa, sua renda (bolsa e aulas) e um orçamento de gastos.
- **`financeiro/`**: **Projeto Financeiro, Módulo 2**. Contas, lançamentos de débito e crédito, fechamentos, conciliação e extrato mensal.

O Módulo 2 foi criado como pacote novo para não quebrar o Módulo 1, que continua funcionando e testado.

## Estrutura de pastas

```text
projects_poo2/
├── ecommerce/                 # referência de estilo
│   ├── categoria.py
│   ├── produto.py
│   ├── cliente.py
│   ├── carrinho.py
│   ├── item_carrinho.py
│   ├── pedido.py
│   ├── item_pedido.py
│   ├── status_pedido.py
│   └── pagamento.py
├── financas/                  # Projeto Financeiro: Módulo 1
│   ├── pessoa.py
│   ├── categoria_gasto.py
│   ├── gasto.py
│   ├── orcamento.py
│   └── item_orcamento.py
├── financeiro/                # Projeto Financeiro: Módulo 2
│   ├── categoria.py
│   ├── conta.py
│   ├── lancamento.py
│   ├── transferencia.py
│   ├── fechamento.py
│   ├── conciliacao.py
│   └── extrato.py
├── interface/                 # tela web local (só usa as classes do financeiro/)
│   ├── servidor_web.py
│   └── web/index.html
├── tests/                     # testes; os do Módulo 2 ficam em tests/financeiro/
├── main.py                    # python main.py → abre a interface
├── requirements.txt
└── README.md
```

## Classes e responsabilidades

### `ecommerce/`

| Classe | Responsabilidade |
| --- | --- |
| `Categoria` | Agrupa produtos por nome. |
| `Produto` | Nome, preço, estoque e categoria; aplica desconto e altera preço. |
| `Cliente` | Dono do carrinho e do histórico de pedidos; finaliza a compra. |
| `Carrinho` / `ItemCarrinho` | Itens ainda em escolha; calcula total e gera um `Pedido`. |
| `Pedido` / `ItemPedido` | Compra efetivada; guarda o preço do momento e controla o status. |
| `StatusPedido` | Constantes de status e as transições válidas entre elas. |
| `Pagamento` | Valor pago por um pedido e sua confirmação. |

### `financas/` (Módulo 1)

| Classe | Responsabilidade |
| --- | --- |
| `Pessoa` | Recebe bolsa, dá aulas, soma a renda e calcula o saldo frente ao orçamento. |
| `CategoriaGasto` | Classifica gastos (necessidades, desejos, poupança…). |
| `Gasto` | Nome, valor, quantidade de parcelas e categoria; indica se está pendente, aplica desconto e reajusta o valor. |
| `Orcamento` / `ItemOrcamento` | Lista planejada de gastos do mês e seu total. |

### `financeiro/` (Módulo 2)

| Classe | Responsabilidade |
| --- | --- |
| `Categoria` | Classifica lançamentos (Renda, Moradia, Lazer…). Nome obrigatório. |
| `Conta` | Saldo de uma conta; `creditar` e `debitar` com valor finito e positivo. O saldo só muda por esses métodos (e, na prática, quem chama é o `Fechamento.fechar()`). |
| `Lancamento` | Um movimento com descrição, valor (finito e > 0, sem `nan`/`inf`), data, categoria, tipo (`Lancamento.DEBITO` ou `Lancamento.CREDITO`) e, opcionalmente, uma `Conta`. O sinal vem do tipo, via `valor_com_sinal()`. É **travado** (`travar()`) quando o fechamento fecha: depois disso, `descricao` e `valor` não mudam mais. |
| `Fechamento` | Agrupa lançamentos de um período, calcula totais e saldo, e pode ser **fechado**. Ao fechar, impede adicionar/remover lançamentos, trava cada lançamento e aplica o efeito dele na `Conta` (crédito → `creditar`, débito → `debitar`). `adicionar_transferencia()` insere os dois lados juntos, e `remover()` de um lado tira o par inteiro. `saldo_por_conta()` mostra esse efeito antes de fechar, sem aplicar. |
| `Transferencia` | Move dinheiro entre duas contas diferentes: cria um débito na origem e um crédito no destino, com o mesmo valor e a mesma data. `Lancamento.eh_transferencia()` identifica esses lançamentos. |
| `Conciliacao` | Confere se débitos e créditos batem (com precisão de centavos). `validar()` lança erro com mensagem detalhada. `de_fechamento()` considera **só transferências**. |
| `Extrato` | Relatório de um mês/ano sobre vários fechamentos: filtra pela data, totaliza, detecta conciliação pendente e gera um `resumo()` em `dict`. |

## Como rodar

Requer Python 3.10 ou superior.

```bash
pip install -r requirements.txt
pytest
```

Para uma saída mais enxuta, use `pytest -q`. Para rodar só o Módulo 2:

```bash
pytest tests/test_categoria_financeiro.py tests/test_conta.py tests/test_lancamento.py \
       tests/test_fechamento.py tests/test_conciliacao.py tests/test_extrato.py \
       tests/test_fluxo_completo_financeiro.py
```

Exemplo de uso do Módulo 2:

```python
from datetime import date
from financeiro.categoria import Categoria
from financeiro.lancamento import Lancamento
from financeiro.fechamento import Fechamento
from financeiro.extrato import Extrato

renda, moradia = Categoria("Renda"), Categoria("Moradia")
fech = Fechamento([
    Lancamento("Bolsa", 1200.0, date(2026, 11, 5), renda, Lancamento.CREDITO),
    Lancamento("Aluguel", 1100.0, date(2026, 11, 5), moradia, Lancamento.DEBITO),
])
fech.fechar()

Extrato(11, 2026, [fech]).resumo()
# {'periodo': '11/2026', 'total_lancamentos': 2, 'total_debitos': 1100.0,
#  'total_creditos': 1200.0, 'saldo_final': 100.0, 'conciliacao_pendente': True}
```

## Decisões de projeto — Módulo 2

### 1. No `Fechamento`, os lançamentos são copiados ou referenciados?

**Referenciados.** O `Fechamento` guarda na lista interna os próprios objetos `Lancamento`, não cópias deles. Os motivos:

- Um lançamento é uma entidade com identidade própria: o "aluguel de novembro" é um só, esteja num fechamento, num extrato ou numa conciliação. Copiá-lo criaria vários "aluguéis" que poderiam divergir entre si.
- É isso que permite ao `Fechamento` recusar o **mesmo objeto** duas vezes (`adicionar` compara por identidade, `is`) e ao `Extrato` não contar duas vezes um lançamento que aparece em dois fechamentos.

O que é protegido é a **lista**, não os objetos:

- A property `lancamentos` devolve `list(self._lancamentos)`. Quem recebe pode mexer à vontade na cópia sem alterar o fechamento.
- O construtor também copia a lista recebida. Alterar depois a lista original não afeta o fechamento.
- Depois de `fechar()`, `adicionar` e `remover` lançam `ValueError`. A composição do fechamento fica congelada.

Como os objetos são referenciados, um lançamento alterado depois do fechamento mudaria os totais. Para impedir isso, o `Fechamento.fechar()` chama `travar()` em cada lançamento, e os setters de `descricao` e `valor` passam a lançar `ValueError`. A composição (lista) e o conteúdo (valores) ficam congelados, sem precisar copiar os lançamentos. Enquanto o período está aberto, editar o valor continua permitido.

**Comparação com o e-commerce:** o `Pedido` faz uma escolha intermediária. Ele referencia o `Produto`, mas copia o preço em `ItemPedido.preco_no_momento`, porque o preço do produto muda com o tempo e o pedido precisa lembrar quanto foi cobrado. Em ambos, a lista interna sai como cópia (`Pedido.itens` → `list(self._itens)`), e o objeto trava alterações num certo estado: o `Pedido` recusa itens fora do status `CRIADO`, e o `Fechamento` recusa alterações depois de `fechar()`.

### 2. `Conciliacao` é uma classe própria ou um método de `Fechamento`?

**Classe própria** (`financeiro/conciliacao.py`), por **responsabilidade única**:

- O `Fechamento` sabe **agrupar** lançamentos e somá-los. A `Conciliacao` sabe **conferir** se débitos e créditos batem, com regra de tolerância de centavos e mensagem de erro própria. São motivos diferentes para mudar.
- A conciliação não depende de um fechamento. Ela recebe duas listas e pode ser usada sobre qualquer conjunto de lançamentos. O `Extrato` aproveita isso e concilia os lançamentos de um mês que vêm de vários fechamentos, algo que um método de `Fechamento` não conseguiria fazer.
- Para o caso comum existe o atalho `Conciliacao.de_fechamento(fechamento)`, que separa por tipo os lançamentos **de transferências** (ver decisão 8). O vínculo fica do lado da conciliação, e o `Fechamento` não precisa conhecê-la.
- O construtor garante que a lista de débitos só tem débitos e a de créditos só tem créditos. É uma invariante que pertence à conciliação, não ao fechamento.

**Comparação com o e-commerce:** é a mesma relação entre `Pedido` e `Pagamento`. O pedido sabe seus itens e seu total, e o pagamento é uma classe separada que trata valor e confirmação. Em ambos os casos, misturar as duas responsabilidades numa só classe a deixaria maior e mais difícil de testar.

### 3. O que acontece num período sem lançamentos e quando a conciliação não bate?

**Período sem lançamentos é um caso válido, não um erro.**

- `Fechamento()` vazio pode ser criado e fechado; seus totais e saldo são `0.0`.
- `Conciliacao([], [])` está conciliada (0 = 0), e `validar()` não lança erro.
- Um `Extrato` de um mês sem lançamentos (sem fechamentos, ou com fechamentos só de outros meses) devolve `total_lancamentos = 0`, totais `0.0` e `conciliacao_pendente = False`.

A justificativa: um mês sem movimento é uma situação real (por exemplo, uma conta parada), e tratar isso como exceção obrigaria todo código cliente a capturar erro para algo normal.

**Quando a conciliação não bate, há duas formas de saber:**

- `esta_conciliada()` devolve `False`, para quem só quer consultar.
- `validar()` lança `ValueError` com uma mensagem que já diz o que está errado, por exemplo:
  `Conciliação falhou: débitos R$ 150.00 ≠ créditos R$ 100.00 (diferença R$ 50.00)`
- O `Extrato` **não** lança erro: ele reporta `conciliacao_pendente = True` no `resumo()`, porque um relatório deve mostrar a pendência, não deixar de existir por causa dela. Quem quiser o detalhe chama `extrato.conciliacao().validar()`.

A comparação usa os valores arredondados em centavos (`round(..., 2)`), para que imprecisões de ponto flutuante (0.1 + 0.2 ≠ 0.3) não gerem pendências falsas, enquanto R$ 0,01 de diferença real continua sendo detectado.

**Comparação com o e-commerce:** `Carrinho.finalizar()` e `Cliente.finalizar_compra()` tratam o "vazio" como erro (`"Carrinho vazio"`), porque não faz sentido gerar um pedido sem itens. No financeiro, um período vazio é informação válida. Já a regra quebrada vira `ValueError` com mensagem clara nos dois projetos, como a `"Transicao invalida: ..."` do `Pedido`.

### 4. Por que `Extrato` é uma classe separada?

- **Junta várias fontes:** um extrato mensal combina **vários** fechamentos e filtra os lançamentos **pela data**, não pelo fechamento em que estão. Um lançamento de 01/12 dentro de um fechamento de novembro fica de fora do extrato de novembro. Essa lógica não pertence a nenhum fechamento individual.
- **Tem dados próprios:** mês e ano, com validação (mês de 1 a 12), e o período formatado `"MM/AAAA"`.
- **É uma consulta, não um registro:** o extrato não guarda totais, apenas calcula a partir dos fechamentos quando é pedido. Assim, ele nunca fica desatualizado em relação aos dados.
- **Combina as outras classes sem misturá-las:** usa `Fechamento` para obter os lançamentos e `Conciliacao` para detectar pendência, e entrega tudo num `resumo()` em `dict`, pronto para exibir ou serializar.

**Comparação com o e-commerce:** o mais parecido é o histórico do `Cliente` (`Cliente.pedidos`), que reúne vários pedidos. No e-commerce isso ficou como uma lista dentro do cliente, porque não há relatório sobre ela. No financeiro, o relatório tem regras próprias (período, filtro, totais, conciliação), e por isso merece uma classe própria.

### 5. Por que o saldo da `Conta` só muda no fechamento?

- Um lançamento em período aberto ainda é rascunho: pode ser editado ou removido. Se ele já mexesse na conta, cada correção exigiria desfazer e refazer o efeito, e um erro no meio deixaria o saldo inconsistente.
- Com a aplicação em um único ponto (`fechar()`), o efeito acontece **uma só vez**: fechar duas vezes dá erro, e um lançamento que aparece em dois fechamentos só afeta a conta no primeiro.
- Quem quer ver o impacto antes usa `Fechamento.saldo_por_conta()`. A interface mostra os dois números: **saldo** (real, depois dos fechamentos) e **previsto** (saldo + efeito do período aberto).
- Lançamentos sem conta são válidos e só entram nos totais do fechamento.

### 6. Por que o lançamento trava ao fechar?

Fechar um período é afirmar "estes números estão fechados". Se `lancamento.valor = 999` ainda funcionasse depois, os totais e o saldo da conta (já aplicado) divergiriam sem aviso. Travar na hora de fechar mantém a regra no domínio, e não depende de a interface se comportar. O `ValueError` diz que o lançamento pertence a um período fechado.

### 7. Por que a conciliação não bloqueia o fechamento?

Fechar e conciliar são perguntas diferentes: "o período acabou?" e "débitos e créditos batem?". Num orçamento real o saldo do mês quase nunca é zero, então exigir a igualdade impediria fechar quase todo período, e o extrato ficaria sempre vazio. A pendência continua visível: a interface mostra o aviso no período aberto e o `Extrato.resumo()` traz `conciliacao_pendente`. Quem precisar de uma conferência rígida chama `Conciliacao.validar()`.

> Com a decisão 8, a conciliação do *fechamento* só olha transferências, então a pendência dele só aparece quando falta um lado. O `Extrato` ainda compara todos os débitos e créditos do mês.

### 8. O que é conciliado agora (só transferências) e por quê

`Conciliacao.de_fechamento()` considera apenas os lançamentos criados por uma `Transferencia`. Receitas e despesas comuns não entram.

- **Segundo o Cap. 6 do material, conciliar é conferir que os "débitos em uma conta batem com os créditos em outra".** Isso descreve movimento *entre contas*: o que sai de uma tem de entrar na outra. Numa transferência isso é uma regra de verdade (o par tem o mesmo valor e a mesma data), e uma divergência indica erro.
- Uma receita ou despesa comum não tem contrapartida: o salário entra de fora e o mercado sai para fora. Exigir que "bata" com algo não faz sentido, e é o problema das versões anteriores, em que quase todo período aparecia como pendente.
- A `Transferencia` garante o par ao nascer, e o `Fechamento` o mantém: `adicionar_transferencia()` insere os dois lados juntos, e `remover()` de um lado remove o par inteiro. A pendência só aparece se alguém separar o par por fora (por exemplo, adicionando só `t.debito` com `adicionar()`).
- Ao fechar, o saldo total das contas não muda: o que a origem perde, o destino ganha.

### 9. Uma transferência exige saldo suficiente na origem

- `Fechamento.adicionar_transferencia()` recusa a transferência se o valor passar do saldo **disponível** da conta de origem, com `ValueError("Saldo insuficiente na conta ...: disponível R$ X, transferência de R$ Y")`.
- O disponível é o saldo real **mais o efeito dos lançamentos já presentes no período aberto**. Assim, duas transferências seguidas da mesma conta somam o que já saiu, e um crédito pendente na própria conta conta como saldo.
- O saldo real só muda no fechamento (decisão 5), então a conta gasta no período aberto só "volta" depois de fechar o período anterior.
- O `fechar()` confere de novo: se alguém removeu o crédito que sustentava uma transferência, o fechamento é recusado antes de aplicar qualquer coisa.
- A regra vale só para transferências. Despesas comuns continuam podendo deixar a conta negativa.
