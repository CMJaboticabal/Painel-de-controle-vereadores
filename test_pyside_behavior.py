"""Documenta que QListWidgetItem.data() devolve CÓPIA dos dados (não referência).

Por isso o código do painel precisa chamar setData() ao alterar um vereador.
"""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QListWidget, QListWidgetItem
except ImportError:  # PySide6 ausente
    QApplication = None


@unittest.skipIf(QApplication is None, "PySide6 não instalado")
class TestQListWidgetItemData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_data_retorna_copia(self):
        lista = QListWidget()
        original = {"id": 1, "name": "Original"}
        item = QListWidgetItem("Item")
        item.setData(Qt.ItemDataRole.UserRole, original)
        lista.addItem(item)

        recuperado = item.data(Qt.ItemDataRole.UserRole)
        recuperado["name"] = "Modified"

        self.assertEqual(original["name"], "Original")
        self.assertEqual(item.data(Qt.ItemDataRole.UserRole)["name"], "Original")


if __name__ == "__main__":
    unittest.main()
