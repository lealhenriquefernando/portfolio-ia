# Governança: como uma ideia de IA vira entrega

Este é o roteiro usado nos quatro projetos. Ele serve para decidir cedo o que vale a pena e o que deve parar.

## As cinco portas

| Porta | Pergunta | Segue quando | Para quando |
|---|---|---|---|
| 1. Problema | Quem perde tempo ou dinheiro com isso hoje? | Há um dono e uma medida de antes | A ideia começa pela ferramenta |
| 2. Dados | Podemos usar esses dados? | Origem, permissão e qualidade estão claras | Há dado pessoal sem aprovação |
| 3. Teste | É melhor do que o jeito simples? | Passa no critério combinado antes do teste | Só funciona nos exemplos escolhidos |
| 4. Piloto | Funciona com pessoas reais? | A pessoa aprova, corrige e as correções são medidas | Ninguém usa ou ninguém confere |
| 5. Rotina | Quem cuida depois? | Há dono, custo por mês e alerta de queda | O time do projeto sai sem substituto |

## Quem decide o quê

| Projeto | A IA faz | A pessoa faz |
|---|---|---|
| Triagem | Sugere tipo, urgência e perguntas | Aprova, corrige ou devolve |
| Documentos | Responde com a fonte ou recusa | Mantém as políticas atualizadas e atende as recusas |
| Atas | Escreve o rascunho e aponta a fala | Confere, completa dono e prazo e envia |
| Previsão | Calcula a chance de cada data | Escolhe o risco que aceita e negocia o prazo |

## Riscos e controles

| Risco | Controle | Onde ver |
|---|---|---|
| A IA inventa uma informação | Resposta sem fonte é descartada. Trecho da ata é conferido na transcrição | [`assistente.py`](projetos/documentos/assistente.py), [`atas.py`](projetos/atas/atas.py) |
| A resposta vem fora do formato | Nova tentativa e, se falhar, o caso vai para uma pessoa | [`base.py`](comum/base.py) |
| Um texto tenta dar ordens à IA | As instruções dizem que o conteúdo é dado. A IA não grava nada sozinha | [`triagem.py`](projetos/triagem/triagem.py) |
| Dado pessoal vai para fora da empresa | Só dados fictícios aqui. Em uso real, aprovação de privacidade antes do piloto | Porta 2 |
| O desempenho cai com o tempo | Repetir a mesma avaliação a cada mudança de modelo ou de instrução | `--modo claude` em cada projeto |
| O modelo vira cobrança de pessoas | A previsão não usa o nome de quem executa | [`previsao.py`](projetos/previsao/previsao.py) |

A instrução para tratar o texto como dado reduz o risco, mas não o elimina. Por isso a aprovação humana continua sendo o controle principal.
