"""
Utilitários do Painel de Controle da Tribuna (sem dependência de GUI):
instância única (mutex do Windows), cliente HTTP do servidor interno e
regras de cálculo do aparte.
"""

import ctypes
import json
import threading
import urllib.request

# Mutex para detecção pelo instalador
MUTEX_NAME = "PainelControleTribunaMutex"

# Tolerância de aparte: tempo usado no aparte que NÃO é descontado do orador original
APARTE_TOLERANCE_SECONDS = 60  # 1 minuto
_mutex_handle = None

def create_app_mutex():
    global _mutex_handle
    try:
        kernel32 = ctypes.windll.kernel32
        _mutex_handle = kernel32.CreateMutexW(None, False, MUTEX_NAME)
        # Se GetLastError retornar 183 (ERROR_ALREADY_EXISTS), o mutex já existe
        if kernel32.GetLastError() == 183:
            return False
        return True
    except Exception:
        return True # Fallback se falhar por algum motivo


def api_post(endpoint, data):
    """Envia comando HTTP POST para o servidor Flask em background"""
    def run():
        try:
            url = f"http://127.0.0.1:5000/api/action/{endpoint}"
            req = urllib.request.Request(url)
            req.add_header('Content-Type', 'application/json')
            jsondata = json.dumps(data).encode('utf-8')
            req.add_header('Content-Length', len(jsondata))
            with urllib.request.urlopen(req, jsondata, timeout=1) as response:
                pass # Sucesso
        except Exception as e:
            # Silencioso em caso de erro de conexão (server offline)
            # print(f"Erro API ({endpoint}): {e}")
            pass
    
    threading.Thread(target=run, daemon=True).start()


def calcular_tempo_descontado(tempo_gasto, tolerancia_ativa, tolerancia=APARTE_TOLERANCE_SECONDS):
    """Tempo do aparte que será descontado do orador original.

    Com a tolerância ativa, o primeiro minuto (``tolerancia``) não desconta.
    """
    tempo_gasto = max(0, tempo_gasto)
    if tolerancia_ativa:
        return max(0, tempo_gasto - tolerancia)
    return tempo_gasto
