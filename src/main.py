#!/usr/bin/env python3
"""Cliente CLI de chat para um servidor local de modelos.

Conversa com um servidor local de modelos compatível com API de chat
estilo OpenAI (POST /v1/chat/completions), rodando na própria máquina.
Não inclui nenhum modelo: quem gera as respostas é o servidor local
que a pessoa já tiver instalado e rodando. Sem servidor, use --demo:
respostas locais por regras, rotuladas como demonstração.
Somente biblioteca padrão do Python 3.
"""
import argparse
import json
import re
import socket
import sys
import urllib.error
import urllib.request
from pathlib import Path

URL_PADRAO = "http://127.0.0.1:8080"
MODELO_PADRAO = "modelo-local"
HISTORICO_PADRAO = "historico.json"
ROTULO_DEMO = "[demonstração — sem modelo real]"


class ErroChat(Exception):
    """Erro com mensagem clara em português para a pessoa usuária."""


def normalizar_url(url):
    url = url.strip().rstrip("/")
    if not re.match(r"^https?://", url):
        raise ErroChat(f"URL inválida: {url!r}. Use algo como http://127.0.0.1:8080")
    return url


def _requisicao(url, dados=None, timeout=30):
    corpo = json.dumps(dados).encode("utf-8") if dados is not None else None
    req = urllib.request.Request(
        url, data=corpo,
        headers={"Content-Type": "application/json"},
        method="POST" if dados is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            texto = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        detalhe = e.read().decode("utf-8", "replace")[:300] if e.fp else ""
        raise ErroChat(f"O servidor respondeu com erro HTTP {e.code}. {detalhe}".strip())
    except (socket.timeout, TimeoutError):
        raise ErroChat(f"Tempo esgotado ({timeout}s) esperando o servidor local em {url}. "
                       "O modelo pode estar carregando; tente de novo ou aumente --timeout.")
    except urllib.error.URLError as e:
        raise ErroChat(f"Não consegui conectar em {url} ({e.reason}). "
                       "Confira se o servidor local de modelos está rodando nesse endereço/porta, "
                       "ou use --demo para testar sem servidor.")
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        raise ErroChat(f"O servidor respondeu algo que não é JSON válido: {texto[:200]!r}")


def verificar_saude(url, timeout=10):
    """Tenta GET /v1/models; retorna lista de ids de modelos (pode ser vazia)."""
    dados = _requisicao(normalizar_url(url) + "/v1/models", timeout=timeout)
    modelos = []
    if isinstance(dados, dict):
        for item in dados.get("data", []) or []:
            if isinstance(item, dict) and item.get("id"):
                modelos.append(str(item["id"]))
    return modelos


def enviar_mensagem(url, modelo, historico, timeout=60):
    """Envia o histórico e devolve o texto da resposta do assistente."""
    payload = {"model": modelo, "messages": historico, "stream": False}
    dados = _requisicao(normalizar_url(url) + "/v1/chat/completions", payload, timeout=timeout)
    try:
        conteudo = dados["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise ErroChat(f"Resposta inesperada do servidor (sem choices/message/content): "
                       f"{json.dumps(dados, ensure_ascii=False)[:300]}")
    if not isinstance(conteudo, str) or not conteudo.strip():
        raise ErroChat("O servidor respondeu com conteúdo vazio.")
    return conteudo.strip()


def resposta_demo(mensagem):
    """Resposta local por regras. NÃO é um modelo de linguagem."""
    texto = mensagem.strip().lower()
    if any(p in texto for p in ("oi", "olá", "ola", "bom dia", "boa tarde", "boa noite")):
        corpo = "Olá! Eu sou só o modo demonstração deste cliente de chat."
    elif "seu nome" in texto or "quem é você" in texto or "quem e voce" in texto:
        corpo = ("Não sou um modelo de IA: sou um conjunto de regras locais que existe "
                 "para você testar a interface sem servidor rodando.")
    elif "?" in texto:
        corpo = ("Boa pergunta — mas no modo demonstração eu não sei responder de verdade. "
                 "Suba um servidor local de modelos e rode sem --demo para conversar com um modelo real.")
    elif texto:
        corpo = f'Você escreveu: "{mensagem.strip()}". (Eco de demonstração, sem geração de texto.)'
    else:
        corpo = "Mensagem vazia. Escreva algo ou use /sair."
    return f"{ROTULO_DEMO} {corpo}"


def carregar_historico(caminho):
    p = Path(caminho)
    if not p.exists():
        return []
    try:
        dados = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ErroChat(f"Histórico em {caminho} está ilegível ({e}). Apague o arquivo ou use --historico outro.json.")
    if not isinstance(dados, list) or not all(
            isinstance(m, dict) and m.get("role") in ("system", "user", "assistant")
            and isinstance(m.get("content"), str) for m in dados):
        raise ErroChat(f"Histórico em {caminho} tem formato inesperado; esperado lista de mensagens role/content.")
    return dados


def salvar_historico(caminho, historico):
    Path(caminho).write_text(json.dumps(historico, ensure_ascii=False, indent=2), encoding="utf-8")


def formatar_historico(historico):
    if not historico:
        return "(histórico vazio)"
    rotulos = {"system": "sistema", "user": "você", "assistant": "assistente"}
    return "\n".join(f"{rotulos.get(m['role'], m['role'])}: {m['content']}" for m in historico)


def conversar(args, entrada=input, saida=print):
    historico = carregar_historico(args.historico)
    if args.demo:
        saida("Modo demonstração: respostas locais por regras, SEM modelo real. Comandos: /limpar /historico /sair")
    else:
        saida(f"Conectando em {args.url} (modelo: {args.modelo}). Comandos: /limpar /historico /sair")
    while True:
        try:
            linha = entrada("você> ")
        except (EOFError, KeyboardInterrupt):
            saida("\nAté logo!")
            break
        texto = linha.strip()
        if not texto:
            continue
        if texto == "/sair":
            saida("Até logo!")
            break
        if texto == "/limpar":
            historico = []
            salvar_historico(args.historico, historico)
            saida("Histórico limpo.")
            continue
        if texto == "/historico":
            saida(formatar_historico(historico))
            continue
        historico.append({"role": "user", "content": texto})
        try:
            resposta = resposta_demo(texto) if args.demo else enviar_mensagem(
                args.url, args.modelo, historico, timeout=args.timeout)
        except ErroChat as e:
            historico.pop()  # não salva pergunta sem resposta
            saida(f"Erro: {e}")
            continue
        historico.append({"role": "assistant", "content": resposta})
        salvar_historico(args.historico, historico)
        saida(f"assistente> {resposta}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="inteligencia-artificial-local",
        description="Cliente CLI de chat para um servidor local de modelos compatível "
                    "com API de chat estilo OpenAI (POST /v1/chat/completions) em localhost. "
                    "Não inclui modelo nenhum; use --demo para testar a interface sem servidor.")
    parser.add_argument("--url", default=URL_PADRAO,
                        help=f"endereço base do servidor local (padrão: {URL_PADRAO})")
    parser.add_argument("--modelo", default=MODELO_PADRAO,
                        help=f"nome do modelo pedido ao servidor (padrão: {MODELO_PADRAO})")
    parser.add_argument("--historico", default=HISTORICO_PADRAO,
                        help=f"arquivo JSON do histórico da conversa (padrão: {HISTORICO_PADRAO})")
    parser.add_argument("--timeout", type=float, default=60,
                        help="segundos de espera por resposta do servidor (padrão: 60)")
    parser.add_argument("--verificar", action="store_true",
                        help="só verifica se o servidor responde (GET /v1/models) e sai")
    parser.add_argument("--demo", action="store_true",
                        help="modo demonstração offline: respostas locais por regras, sem modelo real")
    parser.add_argument("--mensagem", metavar="TEXTO",
                        help="envia uma única mensagem, mostra a resposta e sai (sem modo interativo)")
    args = parser.parse_args(argv)
    try:
        if args.verificar:
            modelos = verificar_saude(args.url, timeout=min(args.timeout, 15))
            print(f"Servidor respondeu em {args.url}. Modelos anunciados: "
                  f"{', '.join(modelos) if modelos else '(nenhum listado)'}")
            return 0
        if args.mensagem is not None:
            historico = carregar_historico(args.historico)
            historico.append({"role": "user", "content": args.mensagem})
            resposta = resposta_demo(args.mensagem) if args.demo else enviar_mensagem(
                args.url, args.modelo, historico, timeout=args.timeout)
            historico.append({"role": "assistant", "content": resposta})
            salvar_historico(args.historico, historico)
            print(resposta)
            return 0
        return conversar(args)
    except ErroChat as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
