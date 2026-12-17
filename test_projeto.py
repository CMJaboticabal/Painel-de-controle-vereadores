"""Verificações básicas de integridade do projeto (sem GUI nem hardware)."""

import json
import py_compile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent


class TestIntegridade(unittest.TestCase):
    def test_todos_os_py_compilam(self):
        for arq in sorted(ROOT.glob("*.py")):
            with self.subTest(arquivo=arq.name):
                py_compile.compile(str(arq), doraise=True)

    def test_jsons_de_dados_validos(self):
        for arq in [ROOT / "vereadores.json", *sorted((ROOT / "presets").glob("*.json"))]:
            with self.subTest(arquivo=arq.name):
                self.assertIsInstance(json.loads(arq.read_text(encoding="utf-8")), (list, dict))

    def test_requirements_em_utf8(self):
        for nome in ("requirements.txt",):
            texto = (ROOT / nome).read_bytes()
            self.assertNotIn(b"\x00", texto, f"{nome} parece estar em UTF-16")
            texto.decode("utf-8")


if __name__ == "__main__":
    unittest.main()
