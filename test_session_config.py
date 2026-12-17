"""Testes do SessionConfig usando um diretório de dados temporário."""

import json
import os
import tempfile
import unittest
from unittest import mock

from session_config import SessionConfig


class TestSessionConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patcher = mock.patch.dict(os.environ, {"LOCALAPPDATA": self.tmp.name})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_cria_estrutura_de_dados(self):
        cfg = SessionConfig()
        base = os.path.join(self.tmp.name, "PainelControleTribuna")
        self.assertEqual(os.path.abspath(cfg.config_dir), os.path.abspath(base))
        self.assertTrue(os.path.isdir(os.path.join(base, "fotos")))
        self.assertTrue(os.path.isdir(os.path.join(base, "presets")))

    def test_persistencia_entre_instancias(self):
        cfg = SessionConfig()
        cfg.set_session_name("Sessão Ordinária 10")
        cfg.set_arduino_port("COM7")
        outra = SessionConfig()
        self.assertEqual(outra.get_session_name(), "Sessão Ordinária 10")
        self.assertEqual(outra.get_arduino_port(), "COM7")

    def test_json_salvo_e_valido(self):
        cfg = SessionConfig()
        cfg.set_city_name("Cidade Teste")
        with open(cfg.config_path, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["city_name"], "Cidade Teste")

    def test_json_corrompido_usa_padroes(self):
        cfg = SessionConfig()
        with open(cfg.config_path, "w", encoding="utf-8") as f:
            f.write("{ nao e json")
        recarregada = SessionConfig()
        self.assertIsInstance(recarregada.get_colors(), dict)
        self.assertTrue(recarregada.get_active_list())

    def test_migra_session_number_para_session_name(self):
        cfg = SessionConfig()
        with open(cfg.config_path, "w", encoding="utf-8") as f:
            json.dump({"session_number": "42ª"}, f)
        self.assertEqual(SessionConfig().get_session_name(), "42ª")


if __name__ == "__main__":
    unittest.main()
