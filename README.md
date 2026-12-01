# Sistema de Assentos de Cinema: Filas Autorreferenciadas e Tabela Hash

**Projeto acadêmico de Estruturas de Dados**

Este repositório apresenta a implementação de um sistema de bilheteria de cinema que gerencia **clientes, ingressos, reservas e disponibilidade de assentos**. O projeto foi desenvolvido por **[João Pedro Pacheco Santos](https://github.com/joaoPPS)** e **[seu nome completo](link do seu github)**.

O foco é demonstrar, na prática, como **filas encadeadas com nós autorreferenciados** e **tabelas hash** podem organizar operações de atendimento e reserva de maneira eficiente, sem depender de implementações prontas dessas estruturas.

## Visão geral

O sistema simula o atendimento de uma bilheteria: clientes entram em uma fila, são atendidos em ordem de chegada e podem reservar um ou mais assentos. Cada reserva gera um ingresso com identificador, titular e código do assento.

Além da aplicação em terminal, o projeto inclui um servidor HTTP em Python e uma interface web para visualizar e operar a bilheteria.

### Funcionalidades

- Adicionar clientes ao final da fila de atendimento.
- Atender o próximo cliente conforme a política **FIFO** (*First In, First Out*).
- Reservar um ou vários assentos durante um atendimento.
- Validar códigos de assentos e impedir reservas duplicadas.
- Consultar a disponibilidade e o titular de um assento reservado.
- Cancelar reservas e liberar assentos.
- Exibir o mapa da sala e os totais de assentos livres e ocupados.
- Inspecionar, pela API, os nós da fila e os buckets ocupados da tabela hash.

## Estruturas de dados utilizadas

### 1. Fila autorreferenciada

A classe `FilaAtendimento` é construída com objetos `NoFila`, que armazenam um dado e uma referência `proximo` para o nó seguinte. A fila mantém referências para `inicio` e `fim`, permitindo inserir no final e remover do início em **O(1)**.

```text
INÍCIO → [Mariana | próximo] → [Lucas | próximo] → [Rafael | None] ← FIM
```

A estrutura preserva a ordem de chegada dos clientes. Também é reutilizada no processamento de múltiplos códigos de assento informados em uma única operação.

### 2. Tabela hash de assentos

A classe `TabelaHashAssentos` utiliza um vetor de **97 buckets** e uma função hash polinomial com multiplicador **31** para transformar códigos como `A1` ou `C4` em índices.

Em caso de colisão, os registros são armazenados por **encadeamento separado**, usando objetos `NoHash` ligados pelo atributo `proximo`. Cada chave aponta para um objeto `Ingresso`, com `ticket_id`, `cliente` e `assento`.

As operações de inserção, busca e remoção têm custo **O(1) esperado, em média**, mas podem chegar a **O(n)** quando há muitas colisões em um mesmo bucket.

### Complexidade das operações

| Operação | Estrutura | Complexidade |
| --- | --- | --- |
| Adicionar cliente | Fila encadeada | O(1) |
| Atender/remover primeiro cliente | Fila encadeada | O(1) |
| Consultar primeiro cliente | Fila encadeada | O(1) |
| Buscar assento | Tabela hash | O(1) médio; O(n) no pior caso |
| Inserir reserva | Tabela hash | O(1) médio; O(n) no pior caso |
| Cancelar reserva | Tabela hash | O(1) médio; O(n) no pior caso |
| Exibir todos os assentos | Percurso da sala | O(F × C), em média, para F fileiras e C colunas |

> As complexidades médias da tabela hash pressupõem uma distribuição adequada das chaves. Não são garantias de tempo constante em todos os casos.

## 📁 Estrutura do projeto

```text
projeto-cinema/
├── cinema_principal.py   # Estruturas de dados, regras de negócio e menu de terminal
├── cinema.py             # Servidor HTTP e endpoints da API
├── index.html            # Interface web da bilheteria
└── README.md             # Documentação do projeto
```

### Pré-requisitos

Instale o **Python 3.10 ou superior** e mantenha `cinema.py`, `cinema_principal.py` e `index.html` na mesma pasta.

### Opção 1 — Executar pelo terminal

No diretório do projeto, execute:

```bash
python cinema_principal.py
```

O programa apresenta um menu para visualizar a sala, adicionar clientes, atender a fila, consultar assentos e cancelar reservas.

### Opção 2 — Executar a interface web

No mesmo diretório, inicie o servidor:

```bash
python cinema.py
```

Em seguida, acesse no navegador:

**http://localhost:8000**

O servidor entrega a página `index.html` e disponibiliza os endpoints usados pela interface. **Não é suficiente abrir o HTML diretamente como arquivo local**, pois as ações dependem da API Python em execução.

> O servidor usa `localhost` e a porta `8000`. A execução web depende de essa porta estar disponível. As informações são mantidas em memória e não são persistidas após o encerramento do processo.

## API HTTP

| Método | Endpoint | Finalidade |
| --- | --- | --- |
| `GET` | `/api/estado` | Retorna estado da fila, sala e buckets ativos da tabela hash |
| `POST` | `/api/fila` | Adiciona cliente (`nome`) |
| `POST` | `/api/atender` | Atende o próximo cliente e solicita assentos (`assentos`) |
| `POST` | `/api/consultar` | Consulta um assento (`assento`) |
| `POST` | `/api/cancelar` | Cancela uma reserva (`assento`) |

Exemplo de requisição para adicionar um cliente:

```bash
curl -X POST http://localhost:8000/api/fila \
  -H "Content-Type: application/json" \
  -d '{"nome":"Ana Silva"}'
```

Exemplo de atendimento com dois assentos:

```bash
curl -X POST http://localhost:8000/api/atender \
  -H "Content-Type: application/json" \
  -d '{"assentos":"C4, C5"}'
```

## Exemplo de funcionamento

Na configuração padrão, a sala possui **5 fileiras e 8 colunas**, totalizando **40 assentos**, identificados de `A1` a `E8`.

1. Um cliente entra na fila.
2. O sistema seleciona o primeiro cliente para atendimento.
3. O cliente informa um ou mais assentos, como `C4, C5`.
4. Cada código é validado e consultado na tabela hash.
5. Para cada assento válido e livre, um ingresso é criado e a reserva é registrada.
6. O mapa da sala passa a indicar os lugares ocupados; reservas também podem ser consultadas ou canceladas.

**Observação:** o cliente é removido da fila ao iniciar o atendimento, mesmo que nenhuma reserva seja concluída.

## Objetivos de aprendizagem

O projeto permite observar conceitos fundamentais de Estruturas de Dados em uma aplicação concreta: referências entre nós, inserção e remoção em filas, funções de espalhamento, tratamento de colisões, análise de complexidade e integração de uma lógica de negócio em Python com uma interface web.

## Autoria e orientação

**Desenvolvimento:** João Pedro Pacheco Santos  

## Contato

**João Pedro Pacheco Santos**  
E-mail: **jpcontato000@gmail.com**

**seu nome completo**  
E-mail: **seu email**