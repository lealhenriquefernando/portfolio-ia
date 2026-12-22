"""Funções usadas pelos quatro projetos: caminhos, leitura, gravação e chamada ao Claude."""
import json
import os
import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODELO = os.environ.get("MODELO_CLAUDE", "claude-haiku-5-5")


def ler_json(caminho):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def gravar_json(caminho, conteudo):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho).write_text(json.dumps(conteudo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def publicar(nome, conteudo):
    """Grava o resultado que a página web lê."""
    gravar_json(RAIZ / "web" / "dados" / f"{nome}.json", conteudo)


def normalizar(texto):
    """Minúsculas, sem acento e sem pontuação."""
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    sem_acento = "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", sem_acento).strip()


def cliente():
    """Abre a conexão com a API. A chave vem da variável ANTHROPIC_API_KEY, nunca do código."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("Defina a variável ANTHROPIC_API_KEY para usar --modo claude. O modo local roda sem chave.")
    import anthropic
    return anthropic.Anthropic()


def extrair(api, instrucoes, texto, formato, tentativas=2):
    """Pede ao Claude uma resposta no formato definido.

    Devolve None quando a resposta não segue o formato. Quem chama manda o caso para uma pessoa.
    """
    from pydantic import ValidationError
    for _ in range(tentativas):
        try:
            r = api.messages.parse(model=MODELO, max_tokens=4000, system=instrucoes,
                                   messages=[{"role": "user", "content": texto}], output_format=formato)
        except ValidationError:
            continue
        if r.parsed_output is not None:
            return r.parsed_output
    return None
