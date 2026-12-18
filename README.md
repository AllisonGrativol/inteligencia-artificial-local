# Inteligência Artificial Local

![Inteligência Artificial Local](assets/banner.svg)

<p align="center"><img src="assets/logo.svg" alt="Logotipo Inteligência Artificial Local" width="120"></p>

Cliente de chat no terminal para conversar com um **servidor local de modelos**
compatível com API de chat estilo OpenAI (`POST /v1/chat/completions`), rodando
na sua própria máquina — sem enviar a conversa para a internet.

> **Status:** MVP funcional testado em 2026-12-17 (10 testes automatizados passando).

## O que ele faz (e o que não faz)

- Conversa interativa no terminal, com histórico salvo em JSON.
- Comandos `/limpar`, `/historico` e `/sair` durante a conversa.
- `--verificar` confere se o servidor local responde (`GET /v1/models`) e lista os modelos anunciados.
- `--mensagem "texto"` envia uma mensagem só e sai (bom para scripts).
- Timeout configurável e erros tratados com mensagens claras em português.
- **Não inclui modelo nenhum** e não baixa nada: quem gera as respostas é o
  servidor local de modelos que você já tiver instalado e rodando.
- `--demo` é uma **demonstração offline por regras**, rotulada
  `[demonstração — sem modelo real]` em toda resposta. Serve para testar a
  interface sem servidor; não finge ser um modelo.

## Instalação

Só precisa de Python 3.11+ (biblioteca padrão, sem dependências):

```bash
git clone https://github.com/AllisonGrativol/inteligencia-artificial-local.git
cd inteligencia-artificial-local
python3 src/main.py --help
```

## Uso

Testar sem servidor (demonstração honesta):

```bash
python3 src/main.py --demo
```

Saída real de uma sessão de demonstração:

```text
Modo demonstração: respostas locais por regras, SEM modelo real. Comandos: /limpar /historico /sair
você> oi
assistente> [demonstração — sem modelo real] Olá! Eu sou só o modo demonstração deste cliente de chat.
você> /sair
Até logo!
```

Com um servidor local de modelos rodando (ajuste endereço, porta e modelo):

```bash
python3 src/main.py --verificar --url http://127.0.0.1:8080
python3 src/main.py --url http://127.0.0.1:8080 --modelo meu-modelo
python3 src/main.py --url http://127.0.0.1:8080 --modelo meu-modelo --mensagem "Explique recursão em 2 linhas"
```

Opções: `--historico arquivo.json` (padrão `historico.json`), `--timeout segundos`
(padrão 60). Se o servidor não estiver rodando, o erro diz isso claramente e
sugere o `--demo`, em vez de travar ou inventar resposta.

## Testes

```bash
python3 -m unittest discover -s tests -v
```

10 testes, sem rede externa: sobem um servidor falso local (`http.server` em
thread) e cobrem verificação de saúde, envio, erro HTTP, resposta estranha,
servidor fora do ar, rótulo da demonstração e histórico em JSON.

## Limites honestos

- Sem um servidor local de modelos rodando, não há conversa real — só o `--demo` por regras.
- Sem streaming: a resposta chega inteira de uma vez.
- O histórico é um JSON simples, sem criptografia; não guarde segredos nele.
- A qualidade das respostas depende 100% do modelo do seu servidor local.

## Estrutura

```text
.
├── assets/banner.svg
├── docs/architecture.md
├── src/main.py
├── tests/test_main.py
├── .gitignore
├── LICENSE
├── PROMPT-MUSE.md
└── README.md
```

## PROMPT PARA COLOCAR NO MUSE

Copie o texto abaixo e cole no Muse para ele instalar, implementar, testar e deixar esta ferramenta funcionando no seu computador:

```text
Muse, instale e deixe funcionando neste computador a ferramenta Inteligência Artificial Local.

Repositório: https://github.com/AllisonGrativol/inteligencia-artificial-local
O que ela é: Orquestrador local para executar modelos abertos de linguagem na própria máquina.
Topics do projeto: python, llm, local-ai, inference, privacy, educacao

Faça tudo, nesta ordem, sem pular etapa:

1. ANALISE O REPOSITÓRIO INTEIRO antes de programar: README.md, docs/architecture.md, descrição, topics e estrutura de pastas. Entenda qual é a ferramenta, para quem ela serve e qual é o menor funcionamento real e útil dela. Se algo estiver ambíguo, escolha a opção mais simples e segura e me diga o que escolheu.

2. IMPLEMENTE O CÓDIGO COMPLETO E FUNCIONAL dentro de src/, certinho e organizado: ponto de entrada claro (ex.: src/main.py ou CLI equivalente), código limpo e comentado em português onde ajudar, mensagens de erro claras, sem senha/token/dado pessoal no código, e requirements.txt ou pyproject.toml quando houver dependências (prefira biblioteca padrão e ferramentas gratuitas). Nada de código de mentira, função vazia ou "TODO" no caminho principal.

3. CRIE TESTES em tests/ cobrindo o caminho principal e os erros mais comuns, e RODE os testes até todos passarem. Se um teste falhar, corrija o código, não o teste só para passar.

4. INSTALE A FERRAMENTA NESTE COMPUTADOR: baixe/clone o repositório, instale as dependências, configure o que for preciso e deixe um comando ou atalho pronto para eu usar. Peça minha confirmação antes de instalar algo fora da pasta do projeto ou que peça permissão de administrador, e não apague meus arquivos.

5. DOCUMENTE INSTALAÇÃO E USO passo a passo no README, em português brasileiro simples, com exemplos reais de comando (entrada e saída esperada), para qualquer pessoa saber utilizar a ferramenta certinho sem precisar adivinhar nada. Atualize o README somente com o que foi realmente implementado e testado — nunca apresente como pronto algo que não funciona.

6. ORGANIZE AS IMAGENS: mantenha o banner em assets/banner.svg referenciado no topo do README e, quando fizer sentido, adicione diagrama ou imagem de exemplo em assets/ explicando o fluxo da ferramenta. Deixe a estrutura profissional: README, PROMPT-MUSE.md, docs/architecture.md, LICENSE, .gitignore, src/, tests/ e assets/.

RESPONSABILIDADE: respeite direitos autorais, privacidade, consentimento das pessoas e os termos de uso dos serviços envolvidos. Não implemente nada para burlar proteções, coletar dados de terceiros sem consentimento ou usar a ferramenta de forma abusiva.

7. VERIFIQUE EXECUTANDO DE VERDADE: rode a ferramenta com um exemplo real, mostre a saída, rode os testes de novo e só considere pronto quando funcionar. No final, me entregue um resumo curto: o que a ferramenta faz, onde ficou instalada, o comando para usar, o que foi testado e passou, e como desinstalar se eu quiser.

Meta: sair de repositório só organizado para ferramenta nota 10 — funcionando, testada, documentada e bonita.

AUTONOMIA TOTAL (prompt único): este é um super prompt de ponta a ponta — eu mando uma vez só e você faz tudo lá dentro, sem eu precisar mandar vários comandos depois. Não pare no meio, não faça perguntas desnecessárias e decida sozinho todos os detalhes razoáveis (estrutura, nomes de arquivos, biblioteca gratuita, formato de saída). Só pare e me pergunte se houver bloqueio real de permissão/segurança ou uma decisão que só eu posso tomar. Se uma etapa falhar, tente outra forma segura antes de desistir, e continue até a ferramenta estar funcionando e testada.
```

## Licença

MIT. Consulte `LICENSE`.
