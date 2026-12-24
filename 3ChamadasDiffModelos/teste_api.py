import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


PROVIDERS = {
    "deepseek": {
        "name": "DeepSeek",
        "api_key": "DEEPSEEK_API_KEY",
        "model_key": "DEEPSEEK_MODEL",
        "default_model": "deepseek-v4-pro",
        "url": "https://api.deepseek.com/chat/completions",
    },
    "claude": {
        "name": "Claude",
        "api_key": "CLAUDE_API_KEY",
        "model_key": "CLAUDE_MODEL",
        "default_model": "claude-sonnet-5-6",
        "url": "https://api.anthropic.com/v1/messages",
        "anthropic": True,
    },
    "openai": {
        "name": "OpenAI",
        "api_key": "OPENAI_API_KEY",
        "model_key": "OPENAI_MODEL",
        "default_model": "gpt-6.1-terra",
        "url": "https://api.openai.com/v1/chat/completions",
    },
    "qwen": {
        "name": "Qwen",
        "api_key": "QWEN_API_KEY",
        "model_key": "QWEN_MODEL",
        "default_model": "qwen4-max",
        "url": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions",
    },
}


def ler_env(caminho: Path) -> dict[str, str]:
    valores = {}
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        if linha.startswith("export "):
            linha = linha[7:].lstrip()
        nome, separador, valor = linha.partition("=")
        if not separador:
            continue
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        valores[nome.strip()] = valor
    return valores


def teste_api() -> bool:
    arquivo_env = Path(__file__).resolve().parent.parent / ".env"
    if not arquivo_env.is_file():
        raise SystemExit(f"Arquivo .env não encontrado: {arquivo_env}")

    valores = ler_env(arquivo_env)
    algum_provedor_configurado = False
    falhas = []

    for configuracao in PROVIDERS.values():
        chave = valores.get(configuracao["api_key"])
        if not chave:
            print(f"{configuracao['name']}: ignorado, chave ausente no .env")
            continue

        algum_provedor_configurado = True
        modelo = valores.get(configuracao["model_key"], configuracao["default_model"])
        corpo = {
            "model": modelo,
            "messages": [{"role": "user", "content": "oi"}],
        }
        cabecalhos = {
            "Authorization": f"Bearer {chave}",
            "Content-Type": "application/json",
        }
        if configuracao.get("anthropic"):
            corpo["max_tokens"] = 128
            cabecalhos["anthropic-version"] = "2026-10-21"
        dados = json.dumps(corpo).encode("utf-8")
        requisicao = Request(
            configuracao["url"],
            data=dados,
            headers=cabecalhos,
            method="POST",
        )

        try:
            with urlopen(requisicao, timeout=60) as resposta:
                resultado = json.loads(resposta.read().decode("utf-8"))
            if configuracao.get("anthropic"):
                mensagem = "".join(
                    bloco.get("text", "")
                    for bloco in resultado["content"]
                    if bloco.get("type") == "text"
                )
            else:
                mensagem = resultado["choices"][0]["message"]["content"]
            if not isinstance(mensagem, str) or not mensagem.strip():
                raise ValueError("resposta vazia ou em formato inesperado")
            print(f"{configuracao['name']} ({modelo}): {mensagem}")
        except HTTPError as erro:
            print(f"{configuracao['name']} ({modelo}): erro HTTP {erro.code}")
            falhas.append(configuracao["name"])
        except URLError as erro:
            print(f"{configuracao['name']} ({modelo}): erro de conexão: {erro.reason}")
            falhas.append(configuracao["name"])
        except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as erro:
            print(f"{configuracao['name']} ({modelo}): resposta inválida ({erro})")
            falhas.append(configuracao["name"])

    if not algum_provedor_configurado:
        print("Nenhuma chave de API dos provedores foi encontrada no .env.")
        return False
    if falhas:
        print("Falhas nos provedores: " + ", ".join(falhas))
        return False
    return True


if __name__ == "__main__":
    if not teste_api():
        raise SystemExit(1)