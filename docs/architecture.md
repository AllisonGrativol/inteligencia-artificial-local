# Arquitetura — Inteligência Artificial Local

## Visão geral

Orquestrador local para executar modelos abertos de linguagem na própria máquina.

## Componentes planejados

- Entrada e validação: catálogo de modelos, runtime local, limites de recurso e API local.
- Núcleo: regras isoladas da interface, para facilitar testes.
- Saída: resultados legíveis para pessoas e, quando fizer sentido, formato estruturado para automação.
- Observabilidade: logs sem segredos e mensagens acionáveis.

## Princípios

- Começar pelo menor fluxo completo.
- Não coletar nem enviar dados sem necessidade explícita.
- Falhar de forma segura e explicar o limite encontrado.
- Manter exemplos reproduzíveis e testes junto do código.
