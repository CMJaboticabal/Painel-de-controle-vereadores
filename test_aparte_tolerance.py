"""Testes da tolerância de 1 minuto no desconto de tempo do aparte."""

import unittest

from tribuna_utils import APARTE_TOLERANCE_SECONDS, calcular_tempo_descontado


def calcular_tempo_restante_orador(saved_main_seconds: int, tempo_gasto: int, ativa: bool = True) -> int:
    """Mesma regra usada em PainelPresidente.encerrar_aparte()."""
    return max(0, saved_main_seconds - calcular_tempo_descontado(tempo_gasto, ativa))


class TestAparteTolerance(unittest.TestCase):
    def test_tolerancia_padrao_um_minuto(self):
        self.assertEqual(APARTE_TOLERANCE_SECONDS, 60)

    def test_dentro_da_tolerancia_nao_desconta(self):
        t = APARTE_TOLERANCE_SECONDS
        for gasto in (0, 45, t):
            self.assertEqual(calcular_tempo_descontado(gasto, True), 0)

    def test_acima_da_tolerancia_desconta_excedente(self):
        self.assertEqual(calcular_tempo_descontado(90, True), 30)
        self.assertEqual(calcular_tempo_descontado(180, True), 120)

    def test_tolerancia_desativada_desconta_tudo(self):
        self.assertEqual(calcular_tempo_descontado(45, False), 45)
        self.assertEqual(calcular_tempo_descontado(180, False), 180)

    def test_tempo_negativo_vira_zero(self):
        self.assertEqual(calcular_tempo_descontado(-5, False), 0)

    def test_restauracao_tempo_orador(self):
        # Orador tinha 5 min; aparte usou 1 min 30 s -> desconta só 30 s
        self.assertEqual(calcular_tempo_restante_orador(300, 90), 270)
        self.assertEqual(calcular_tempo_restante_orador(300, 45), 300)
        self.assertEqual(calcular_tempo_restante_orador(300, 180), 180)
        self.assertEqual(calcular_tempo_restante_orador(60, 600), 0)


if __name__ == "__main__":
    unittest.main()
