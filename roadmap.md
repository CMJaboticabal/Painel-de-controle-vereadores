# Roadmap: Sistema de Controle de Tribuna Parlamentar

Estado atual: **v1.8.0**. Legenda: ✅ feito · 🔄 em andamento · 📋 planejado.

## 1. Tecnologias

- **Linguagem:** Python 3.11+
- **Interface desktop:** PySide6 (Painel do Presidente + telas secundárias)
- **Servidor interno:** Flask + Flask-SocketIO (porta 5000), serve o Lower Third para o OBS
- **Hardware:** Arduino + relé 5V via `pyserial`
- **Lower Third:** HTML5/CSS3/JavaScript com Socket.IO
- **Distribuição:** PyInstaller + Inno Setup (instalador Windows)

## 2. Arquitetura

Processo único com várias saídas: Monitor 1 (operador), Monitor 2 / público (plenário, com seleção do monitor), porta serial (relé), e servidor HTTP/WebSocket para o OBS.

## 3. Fases

### Fase 1 — Fundação e servidor local ✅
- ✅ Servidor Flask-SocketIO e cadastro de vereadores (`vereadores.json`, presets)
- ✅ Comunicação serial com o Arduino

### Fase 2 — Hardware e corte de áudio ✅
- ✅ Firmware (`arduino_relay_control.ino`) com lógica fail-safe e timeout de 5 s
- 🔄 Validar em hardware real o mapeamento dos comandos (`ARDUINO_CMD_*` em `config.py`)

### Fase 3 — Interfaces desktop ✅
- ✅ Painel do Presidente: listagem, presets de tempo, play/pause/stop, apartes (com tolerância de 1 min)
- ✅ Tela do plenário (clássica e lateral), seleção de monitor, tema e fundo personalizáveis
- ✅ Importação de vereadores por CSV

### Fase 4 — Lower Third web ✅
- ✅ Página transparente com animações e delay configurável (`LOWER_THIRD_DELAY`)

### Fase 5 — Integração, testes e distribuição 🔄
- ✅ Instalador Windows e auto-atualização via GitHub Releases
- ✅ Testes automatizados e CI (GitHub Actions)
- 🔄 Teste de estresse: quedas de USB e reconexão automática do Arduino
- 📋 Teste de sincronia entre cronômetro do plenário e Lower Third com delay

## 4. Próximos passos

- 📋 Dividir `main.py` e `admin_vereadores.py` em módulos menores
- 📋 Substituir `print` por `logging` nos demais módulos
- 📋 Ampliar a cobertura de testes (servidor, lógica de timer e apartes)

## 5. Hardware (lista de compras)

- Arduino Uno ou Nano + cabo USB
- Módulo relé 5V (1 ou 2 canais) — o firmware atual comanda 2 canais (pinos 7 e 8)
- Cabo de áudio (XLR ou P10) para o jumper de corte
- Caixa de proteção para o Arduino

Detalhes de montagem: `HARDWARE_E_MONTAGEM.md` e `Manual_de_Hardware.html`.
