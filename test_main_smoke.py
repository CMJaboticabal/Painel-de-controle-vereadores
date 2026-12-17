"""Smoke test: main.py importa e o Painel do Presidente abre (Qt offscreen)."""

import os
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, "PySide6 não instalado")
class TestMainSmoke(unittest.TestCase):
    def test_importa_modulos_e_simbolos(self):
        import main
        for nome in ("PainelPresidente", "ArduinoConnectionThread", "api_post",
                     "create_app_mutex", "calcular_tempo_descontado"):
            self.assertTrue(hasattr(main, nome), nome)

    def test_painel_presidente_abre(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.dict(os.environ, {"LOCALAPPDATA": tmp}):
            import main
            app = QApplication.instance() or QApplication([])
            with mock.patch("main.ArduinoConnectionThread.start"):
                janela = main.PainelPresidente()
            self.assertIsNotNone(janela)
            janela.arduino.disconnect()
            janela.close()


if __name__ == "__main__":
    unittest.main()
