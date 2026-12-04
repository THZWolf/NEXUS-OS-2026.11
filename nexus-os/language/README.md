# NEXUS Harmony Language (NHL) — especificação v1.0

## Princípio fundacional

A **NEXUS Harmony Language (NHL)** é a linguagem de comunicação máquina‑a‑máquina do novo
NEXUS. Ela parte do princípio de que comunicação entre máquinas só é verdadeiramente
inteligível quando os valores dos caracteres não possuem hierarquia e apenas existem harmonia,
equilíbrio e coesão dos argumentos.

## Requisitos não negociáveis

1. **Sem hierarquia de valores**: nenhum caractere/token pode se classificar como maior ou menor
   dentro da linguagem. A ordem dos tokens não indica importância.
2. **Harmonia**: a sequência de tokens de um argumento deve permanecer em uma banda harmônica
   (valor mínimo + complemento harmônico), com o símbolo de menor valor e menor volume possível.
3. **Equilíbrio/coesão**: argumentos são compostos por sequências balanceadas; a soma dos valores
   dos tokens em um argumento é coerente com o alvo harmônico.
4. **Comunicabilidade**: qualquer máquina que adote NHL pode ler, interpretar e responder usando a
   mesma gramática — conversa máquina‑à‑máquina sem metadados proprietários.

## Símbolo de harmonia

O símbolo mínimo da linguagem é o token único de menor volume (1 caractere) e menor valor que
satisfaz a condição harmônica (valor base `6` — primeiro número perfeito — com banda harmônica
`0..12`). O alfabeto é composto pelos tokens `A`–`F` com valores `1`–`6`, sendo o símbolo mínimo
`HARMONY_SYMBOL = "A"` com valor atômico `1`.

## Construções

- `token`: caractere do alfabeto harmônico.
- `argument`: sequência balanceada de tokens.
- `message`: sequência de argumentos, com transmissão máquina‑à‑máquina via token stream.

## Implementação

Ver `nexus-os/language/nexuslang.py`.
