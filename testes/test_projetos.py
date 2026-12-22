"""python -m unittest discover testes"""
import unittest
from types import SimpleNamespace as N

import numpy as np

from comum.base import RAIZ, extrair, ler_json
from projetos.atas.atas import Item, conferir
from projetos.documentos.assistente import SEM_RESPOSTA, Busca, responder
from projetos.previsao.previsao import simular
from projetos.triagem.triagem import Triagem

DEMO = ler_json(RAIZ / "web/dados/demonstracoes.json")
POLITICAS = ler_json(RAIZ / "projetos/documentos/dados/politicas.json")
REUNIOES = {r["id"]: r for r in ler_json(RAIZ / "projetos/atas/dados/reunioes.json")}


def api_falsa(**metodos):
    """Imita o cliente do Claude para testar o código sem chave e sem custo."""
    return N(messages=N(**metodos))


class Demonstracoes(unittest.TestCase):
    def test_seguem_o_formato(self):
        for t in DEMO["triagem"]:
            Triagem(**{k: v for k, v in t.items() if k != "pedido_id"})

    def test_fonte_citada_esta_entre_os_trechos_da_busca(self):
        for d in DEMO["documentos"]:
            achados = [t["id"] for t, _, _ in Busca(POLITICAS).buscar(d["pergunta"])]
            self.assertTrue(set(d["fontes"]) <= set(achados), d["pergunta"])
            self.assertEqual(not d["fontes"], d["resposta"] == SEM_RESPOSTA)

    def test_atas_tem_prova_na_transcricao(self):
        for rid, itens in DEMO["atas"].items():
            for i in itens:
                item = Item(**{k: v for k, v in i.items() if k != "pendencias"}).model_dump()
                self.assertEqual(conferir(item, REUNIOES[rid]), i["pendencias"])
                self.assertNotIn("Trecho não encontrado na reunião", i["pendencias"])


class Controles(unittest.TestCase):
    base = {"tipo": "Ação", "texto": "x", "dono": "Caio", "prazo": "2026-11-18", "fala": 1, "trecho": "Eu publico a versão"}

    def test_ata_barra_trecho_inventado_dono_ausente_e_prazo_ruim(self):
        r = REUNIOES["R1"]
        self.assertEqual(conferir(self.base, r), [])
        self.assertIn("Trecho não encontrado na reunião", conferir({**self.base, "trecho": "Eu publico amanhã"}, r))
        self.assertIn("Trecho não encontrado na reunião", conferir({**self.base, "fala": 99}, r))
        self.assertIn("Dono não estava na reunião", conferir({**self.base, "dono": "Bia"}, r))
        self.assertIn("Prazo anterior à reunião", conferir({**self.base, "prazo": "2026-11-01"}, r))
        self.assertIn("Prazo inválido", conferir({**self.base, "prazo": "sexta"}, r))

    def test_resposta_sem_citacao_e_recusada(self):
        api = api_falsa(create=lambda **k: N(content=[N(type="text", text="Pode sim.", citations=None)]))
        self.assertEqual(responder(api, Busca(POLITICAS), "Posso usar pen drive?"), {"resposta": SEM_RESPOSTA, "fontes": []})

    def test_resposta_com_citacao_traz_a_fonte(self):
        api = api_falsa(create=lambda **k: N(content=[N(type="text", text="Não.", citations=[N(document_index=0)])]))
        self.assertEqual(responder(api, Busca(POLITICAS), "Posso usar pen drive?")["fontes"], ["SEG-3"])

    def test_resposta_fora_do_formato_vai_para_uma_pessoa(self):
        self.assertIsNone(extrair(api_falsa(parse=lambda **k: N(parsed_output=None)), "", "", Triagem))


class Simulacao(unittest.TestCase):
    def test_ritmo_constante_da_prazo_exato(self):
        self.assertTrue(np.all(simular([10, 10], 40) == 4))

    def test_sem_entregas_avisa(self):
        with self.assertRaises(ValueError):
            simular([0, 0], 10)


if __name__ == "__main__":
    unittest.main()
