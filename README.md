# Portfólio de IA | Fernando Leal

Quatro projetos de IA para a rotina de quem gerencia demandas, pessoas e prazos. Cada um tem um **teste medido**, um **limite declarado** e uma **pessoa no controle**.

**[Abrir o portfólio](https://lealhenriquefernando.github.io/portfolio-ia/)** · [Governança](GOVERNANCA.md) · [Portfólio de BI](https://lealhenriquefernando.github.io/portfolio-bi/)

> Todos os dados são fictícios. Nenhuma informação vem de empresas ou clientes reais.

## Os quatro projetos

| | O que faz | O que o teste mostrou | Abrir |
|---|---|---|---|
| **Triagem de demandas** | Classifica o pedido, pergunta o que falta e espera aprovação | Exigir 60% de confiança reduz os erros de 31 para 3, mas manda 81 dos 150 pedidos para revisão | [Web](https://lealhenriquefernando.github.io/portfolio-ia/web/triagem.html) · [Código](projetos/triagem) |
| **Assistente de políticas** | Responde citando a fonte ou diz que não sabe | A busca traz o trecho certo nas 22 perguntas com resposta, mas só recusa 3 das 8 sem resposta | [Web](https://lealhenriquefernando.github.io/portfolio-ia/web/documentos.html) · [Código](projetos/documentos) |
| **Atas de reunião** | Separa ações, decisões e riscos, com a fala que comprova | Regras simples acertam 11 de 14 itens, mas só 5 de 9 ações com dono e prazo | [Web](https://lealhenriquefernando.github.io/portfolio-ia/web/atas.html) · [Código](projetos/atas) |
| **Previsão de entrega** | Mostra a chance de cumprir cada data e o risco de cada demanda | A data pela média falhou em 24 de 83 semanas. A de 85% de certeza, em 12 | [Web](https://lealhenriquefernando.github.io/portfolio-ia/web/previsao.html) · [Código](projetos/previsao) |

| Triagem | Assistente de políticas |
|---|---|
| [![Triagem de demandas](imagens/triagem.png)](https://lealhenriquefernando.github.io/portfolio-ia/web/triagem.html) | [![Assistente de políticas](imagens/documentos.png)](https://lealhenriquefernando.github.io/portfolio-ia/web/documentos.html) |
| **Atas de reunião** | **Previsão de entrega** |
| [![Atas de reunião](imagens/atas.png)](https://lealhenriquefernando.github.io/portfolio-ia/web/atas.html) | [![Previsão de entrega](imagens/previsao.png)](https://lealhenriquefernando.github.io/portfolio-ia/web/previsao.html) |

## O que é real e o que é demonstração

| Parte | Situação |
|---|---|
| Classificador, busca, regras das atas, simulação e modelo de risco | Rodam de verdade. Os números deste README saem do código |
| Respostas da IA mostradas nas páginas | Escritas pelo Claude Opus 5.6 durante a construção e salvas em [`demonstracoes.json`](web/dados/demonstracoes.json). Não medem desempenho |
| Integração com a API do Claude | Código pronto e testado com um cliente simulado. A avaliação com a API ainda não foi rodada |

O repositório foi construído com apoio do Claude.

## Como rodar

```
pip install -r requirements.txt
python -m projetos.triagem.triagem
python -m projetos.documentos.assistente
python -m projetos.atas.atas
python -m projetos.previsao.previsao
python -m unittest discover testes
```

Os comandos acima não precisam de chave. Para avaliar com o Claude, defina a variável `ANTHROPIC_API_KEY` e acrescente `--modo claude` nos três primeiros projetos. O resultado vai para a pasta `resultados/`. A API é paga por uso. O modelo padrão é o `claude-haiku-5-5`, e a variável `MODELO_CLAUDE` troca por outro.

Para abrir as páginas no seu computador: `python -m http.server` na raiz e acesse `http://localhost:8000`.

## O que olhar no código

- **Avaliação antes da opinião:** cada pedido da triagem é avaliado por um modelo que não o viu no treino. O modelo de risco treina no passado e é testado nos meses seguintes.
- **Conferência por código:** a ata só aceita um item se o trecho citado existir na transcrição. O assistente descarta resposta sem citação.
- **Recusa como resultado válido:** o conjunto de perguntas inclui oito que as políticas não respondem.
- **Limites à vista:** cada página diz onde o teste é otimista. Na triagem, com os 75 pedidos de texto mais variado, o acerto cai de 79% para 37%.

## Estrutura

```
index.html      página inicial
web/            uma página por projeto, sem dependências
projetos/       código, dados fictícios e gabaritos
comum/          leitura, gravação e chamada ao Claude
testes/         testes dos controles e das demonstrações
GOVERNANCA.md   portas de decisão, papéis, riscos e controles
```
