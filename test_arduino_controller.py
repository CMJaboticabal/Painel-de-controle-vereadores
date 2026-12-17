"""Testes do ArduinoController com porta serial simulada (sem hardware)."""

import threading
import unittest
from unittest import mock

import arduino_controller as ac


class FakePort:
    def __init__(self, device, description="", vid=None):
        self.device, self.description, self.vid = device, description, vid


class FakeSerial:
    def __init__(self, *a, **k):
        self.args, self.kwargs = a, k
        self.is_open = True
        self.written = []
        self.fail = False

    def write(self, data):
        if self.fail:
            raise OSError("porta removida")
        self.written.append(data)

    def close(self):
        self.is_open = False


def run_with_timeout(fn, seconds=3):
    """Executa fn numa thread; retorna (terminou, resultado)."""
    out = []
    t = threading.Thread(target=lambda: out.append(fn()), daemon=True)
    t.start()
    t.join(seconds)
    return (not t.is_alive()), (out[0] if out else None)


@mock.patch("arduino_controller.time.sleep", lambda s: None)
class ArduinoControllerTests(unittest.TestCase):
    def test_usa_baudrate_e_timeout_da_config(self):
        with mock.patch("arduino_controller.serial.Serial", FakeSerial):
            c = ac.ArduinoController()
            self.assertTrue(c.connect("COM3"))
            self.assertEqual(c.serial.args[1], ac.BAUDRATE)
            self.assertEqual(c.serial.kwargs["timeout"], ac.SERIAL_TIMEOUT)

    def test_comandos_e_retorno(self):
        with mock.patch("arduino_controller.serial.Serial", FakeSerial):
            c = ac.ArduinoController()
            c.connect("COM3")
            self.assertTrue(c.cut_audio())
            self.assertTrue(c.open_audio())
            self.assertEqual(c.serial.written,
                             [f"{ac.CMD_CUT_AUDIO}\n".encode(), f"{ac.CMD_OPEN_AUDIO}\n".encode()])

    def test_reconecta_sem_deadlock_quando_desconectado(self):
        with mock.patch("arduino_controller.serial.Serial", FakeSerial), \
             mock.patch("arduino_controller.serial.tools.list_ports.comports",
                        return_value=[FakePort("COM3", "Arduino Uno", 0x2341)]):
            c = ac.ArduinoController()
            done, ok = run_with_timeout(lambda: c.cut_audio())
            self.assertTrue(done, "send_command travou (deadlock no lock)")
            self.assertTrue(ok)

    def test_erro_de_escrita_desconecta_sem_deadlock(self):
        with mock.patch("arduino_controller.serial.Serial", FakeSerial):
            c = ac.ArduinoController()
            c.connect("COM3")
            c.serial.fail = True
            done, ok = run_with_timeout(lambda: c.cut_audio())
            self.assertTrue(done, "disconnect() travou dentro de send_command")
            self.assertFalse(ok)
            self.assertFalse(c.is_connected)

    def test_find_arduino_prefere_placa_conhecida_e_ignora_bluetooth(self):
        portas = [FakePort("/dev/cu.Bluetooth-Incoming-Port", "n/a", None),
                  FakePort("/dev/cu.usbserial-1", "CH340", 0x1A86)]
        with mock.patch("arduino_controller.serial.tools.list_ports.comports", return_value=portas):
            self.assertEqual(ac.ArduinoController().find_arduino(), "/dev/cu.usbserial-1")
        with mock.patch("arduino_controller.serial.tools.list_ports.comports",
                        return_value=portas[:1]):
            self.assertIsNone(ac.ArduinoController().find_arduino())


if __name__ == "__main__":
    unittest.main()
