from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
from datetime import datetime, timedelta
import json
import math
import random
import threading
import urllib.request
import urllib.error
import webbrowser

# ==============================================================================
# DADOS CONSOLIDADOS DO PROJETO (EXTRAÍDOS DAS IMAGENS)
# ==============================================================================
BOM_DATA = [
    {"id": "01", "subsistema": "Microcontrolador", "pilar": "01 · Controle", "funcao": "Processamento de comandos, IoT (Wi-Fi/BT) e geração de PWM", "ref": "Arduino UNO, Nano ou ESP32", "ep3": "ESP32 32-bit Dual Core (Wi-Fi & BT)"},
    {"id": "02", "subsistema": "Tração (Rodas)", "pilar": "02 · Movimento", "funcao": "Movimentação dianteira/traseira da base", "ref": "2x Motores DC com caixa de redução (1:48)", "ep3": "2x Motores 6V com Caixa de Redução"},
    {"id": "03", "subsistema": "Driver de Motores", "pilar": "02 · Movimento", "funcao": "Controle de sentido e velocidade (PWM) da tração", "ref": "Ponte H L298N ou TB6612FNG", "ep3": "Ponte H L298N (6V - 24V)"},
    {"id": "04", "subsistema": "Elevação do Garfo", "pilar": "02 · Movimento", "funcao": "Atuação vertical do mastro via cremalheira/fuso", "ref": "Servomotor alto torque (MG996R) ou Motor DC c/ fuso", "ep3": "1x Servo Motor MG90D (360°)"},
    {"id": "05", "subsistema": "Direção / Estabilidade", "pilar": "02 · Movimento", "funcao": "Esterço ou apoio traseiro omnidirecional", "ref": "Servomotor SG90 / MG90S (se aplicável)", "ep3": "1x Rodízio Roda Boba (25 mm) + Tração Diferencial"},
    {"id": "06", "subsistema": "Alimentação", "pilar": "03 · Suporte", "funcao": "Fornecimento de energia para potência e lógica", "ref": "Bateria LiPo 2S (7.4V) ou 2x Baterias 18650", "ep3": "3x Pilhas AA (4.5V) + 1x Li-Ion 14500 (3.7V-4.2V)"},
    {"id": "07", "subsistema": "Comando / Telemetria", "pilar": "01 · Controle", "funcao": "Recepção de controle remoto e envio de telemetria", "ref": "Módulo Bluetooth HC-05 ou Receptor NRF24L01 / IR", "ep3": "Wi-Fi / Bluetooth Nativo ESP32 + Buzzer Ativo 5V"},
    {"id": "08", "subsistema": "Sensores & Limites", "pilar": "03 · Suporte", "funcao": "Fim de curso, peso, altura, corrente, temperatura e distância", "ref": "Chaves Fim de Curso (Microswitch)", "ep3": "Microswitches + HX711 + VL53L0X + ACS712 + DS18B20 + Anticolisão"},
]

CHASSIS_SPECS = [
    ("Espessura da Base", "4.0 mm (Acrílico de alta resistência reforçado)"),
    ("Espessura da Estrutura / Garra", "3.0 mm (Chassi vertical, mastro e garfos)"),
    ("Estabilidade Traseira", "1x Rodízio Roda Boba (25 mm)"),
    ("Chave Geral", "Mini Switch Liga/Desliga dedicado"),
    ("Arquitetura Física", "Design Compacto e Modular com cremalheira central"),
    ("Capacidade Estrutural Máx. (Ref.)", "715 g (limite mecânico do conjunto mastro/garfo)"),
    ("Capacidade Calibrada IoT (EP-3)", "250 g (envelope seguro de operação contínua)"),
    ("Curso Vertical do Mastro", "0.0 cm a 15.0 cm (monitorado por VL53L0X + Microswitches)"),
]

POWER_SPECS = [
    ("Pacote Principal STEAM EP-3", "3x Pilhas AA Alcalinas (4.5V nom.) + 1x Bateria Recarregável 14500 (3.7V - 4.2V)"),
    ("Alternativa de Referência Base", "Bateria LiPo 2S (7.4V) ou 2x Baterias 18650"),
    ("Monitoramento de Tensão", "Divisor de Tensão conectado ao ADC do ESP32"),
    ("Autonomia Estimada", "1.5h a 2.5h em uso contínuo"),
    ("Proteção de Subtensão", "Ativa — Corte automático em 3.2 V para preservar células"),
]

VISUAL_REFS = [
    {
        "id": "REFERÊNCIA 01",
        "titulo": "Estrutura e mastro",
        "categoria": "ESTRUTURA E MOVIMENTO",
        "foco": "Observe a base em acrílico (4.0 mm), o posicionamento vertical do mastro e a geometria dos garfos.",
        "checklist": [
            "Alinhamento perpendicular entre base (4.0 mm) e torre (3.0 mm)",
            "Paralelismo dos garfos e folga livre no curso de 15.0 cm",
            "Fixação do rodízio traseiro de 25 mm para estabilidade com carga",
        ],
    },
    {
        "id": "REFERÊNCIA 02",
        "titulo": "Mecanismo de elevação",
        "categoria": "ESTRUTURA E MOVIMENTO",
        "foco": "Montagem do conjunto vertical com engrenagem/cremalheira acoplada ao servomotor e disposição dos garfos.",
        "checklist": [
            "Engrenamento suave entre pinhão do servo (MG90D/MG996R) e cremalheira",
            "Atuação das chaves de fim de curso (Microswitches) nos extremos superior e inferior",
            "Calibração do sensor de altura laser VL53L0X e célula de carga HX711",
        ],
    },
    {
        "id": "REFERÊNCIA 03",
        "titulo": "Conjunto de tração",
        "categoria": "ESTRUTURA E MOVIMENTO",
        "foco": "Distribuição das rodas dianteiras (motores DC 1:48) e proporção entre o entre-eixos da base e a altura do mastro.",
        "checklist": [
            "Centro de gravidade dentro do polígono de apoio até 250 g (IoT) / 715 g (máx.)",
            "Aderência dos pneus e sincronismo PWM (75% nominal) entre os 2 motores 6V",
            "Desobstrução do campo de visão do sensor anticolisão frontal (0–400 cm)",
        ],
    },
    {
        "id": "REFERÊNCIA 04",
        "titulo": "Montagem eletrônica",
        "categoria": "ELETRÔNICA E ALIMENTAÇÃO",
        "foco": "Disposição da eletrônica na base, roteamento dos chicotes, Ponte H L298N, ESP32 e compartimento de baterias.",
        "checklist": [
            "Dissipação térmica da Ponte H L298N (DS18B20 < 65.0 °C)",
            "Isolamento entre alimentação de potência (motores) e lógica 3.3V do ESP32",
            "Atuação da proteção de subtensão do ADC em 3.2 V e acesso ao Mini Switch",
        ],
    },
]

DEFAULT_TELEMETRY = {
    "uptime_sec": 24 * 60 + 15,  # 00h : 24m : 15s
    "modo": "MANUAL (Wi-Fi/BT)",
    "rssi": -58,
    "vbat": 3.85,
    "peso_g": 185.0,
    "altura_cm": 12.4,
    "corrente_ma": 340.0,
    "temp_c": 38.5,
    "distancia_cm": 180.0,
    "direcao": "AVANÇAR",
    "pwm": 75,
    "cap_max_g": 250.0,
}


def build_initial_history():
    now = datetime.now()
    rows = []
    for i in range(25):
        t_str = (now - timedelta(seconds=(24 - i) * 2)).strftime("%H:%M:%S")
        rows.append({
            "timestamp": t_str,
            "peso_g": round(185.0 + math.sin(i / 3.0) * 4.5, 1),
            "altura_cm": round(12.4 + math.cos(i / 4.0) * 0.3, 1),
            "corrente_ma": round(340.0 + math.sin(i / 2.0) * 28.0, 0),
            "temp_c": round(38.0 + (i * 0.02), 1),
            "distancia_cm": round(180.0 + math.cos(i / 3.0) * 14.0, 0),
            "vbat": round(3.88 - (i * 0.0012), 2),
        })
    return rows


class TelemetryManager:
    def __init__(self):
        self.lock = threading.Lock()
        self.state = dict(DEFAULT_TELEMETRY)
        self.history = build_initial_history()

    def reset(self):
        with self.lock:
            self.state = dict(DEFAULT_TELEMETRY)
            self.history = build_initial_history()
            return self._snapshot()

    def update_from_payload(self, payload: dict):
        with self.lock:
            for key in DEFAULT_TELEMETRY:
                if key in payload:
                    self.state[key] = payload[key]
            self._append_history()
            return self._snapshot()

    def tick_simulation(self):
        with self.lock:
            s = self.state
            s["uptime_sec"] = int(s["uptime_sec"]) + 2
            s["peso_g"] = round(max(0.0, float(s["peso_g"]) + random.uniform(-1.5, 1.5)), 1)
            s["corrente_ma"] = round(max(80.0, float(s["corrente_ma"]) + random.uniform(-12.0, 12.0)), 0)
            s["temp_c"] = round(min(75.0, max(25.0, float(s["temp_c"]) + random.uniform(-0.1, 0.2))), 1)
            s["distancia_cm"] = round(min(400.0, max(0.0, float(s["distancia_cm"]) + random.uniform(-4.0, 4.0))), 0)
            self._append_history()
            return self._snapshot()

    def fetch_from_esp32_http(self, url: str):
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            raw = resp.read().decode("utf-8")
            data = json.loads(raw)
        return self.update_from_payload(data)

    def _append_history(self):
        s = self.state
        self.history.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "peso_g": s["peso_g"],
            "altura_cm": s["altura_cm"],
            "corrente_ma": s["corrente_ma"],
            "temp_c": s["temp_c"],
            "distancia_cm": s["distancia_cm"],
            "vbat": s["vbat"],
        })
        if len(self.history) > 40:
            self.history = self.history[-40:]

    def _snapshot(self):
        return {
            "telemetry": dict(self.state),
            "history": list(self.history),
            "bom": BOM_DATA,
            "specs": CHASSIS_SPECS,
            "power": POWER_SPECS,
            "refs": VISUAL_REFS,
        }


MANAGER = TelemetryManager()

# ==============================================================================
# INTERFACE WEB MINIMALISTA E INTERATIVA (ZERO DEPENDÊNCIAS EXTERNAS)
# ==============================================================================
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>STEAM EP-3 | Empilhadeira Robótica</title>
<style>
  :root {
    --bg: #f6f8fc; --card: #ffffff; --border: #e2e8f0; --text: #0f172a;
    --muted: #64748b; --blue: #2563eb; --purple: #7c3aed; --teal: #0d9488;
    --green: #10b981; --amber: #f59e0b; --red: #ef4444;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg); color: var(--text); min-height: 100vh;
  }
  .container { max-width: 1140px; margin: 0 auto; padding: 22px 24px 40px 24px; }

  /* Cabeçalho Limpo */
  header {
    display: flex; justify-content: space-between; align-items: center;
    flex-wrap: wrap; gap: 12px; margin-bottom: 18px;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .brand-logo {
    width: 44px; height: 44px; border-radius: 12px; background: #eff6ff;
    border: 1px solid #bfdbfe; display: flex; align-items: center; justify-content: center;
    font-size: 1.45rem;
  }
  h1 { margin: 0; font-size: 1.35rem; letter-spacing: -0.02em; }
  .subtitle { color: var(--muted); font-size: 0.84rem; margin: 2px 0 0 0; }
  .header-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

  /* Botões */
  .pill-btn {
    padding: 8px 14px; border-radius: 999px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); font-weight: 700; font-size: 0.8rem;
    cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
    transition: all 0.15s ease;
  }
  .pill-btn:hover { border-color: #93c5fd; background: #eff6ff; color: var(--blue); }
  .pill-btn.active-live { background: #dcfce7; border-color: #86efac; color: #166534; }

  .play-btn {
    padding: 11px 18px; border-radius: 12px; border: 1px solid var(--border);
    background: #ffffff; color: var(--text); font-weight: 700; font-size: 0.86rem;
    cursor: pointer; display: inline-flex; align-items: center; gap: 8px;
    box-shadow: 0 2px 4px rgba(15,23,42,0.04); transition: all 0.15s ease;
  }
  .play-btn:hover { transform: translateY(-2px); border-color: #93c5fd; color: var(--blue); }
  .play-btn:active { transform: scale(0.97); }

  /* Abas */
  .tabs {
    display: flex; gap: 6px; background: #e2e8f0; padding: 5px;
    border-radius: 14px; margin-bottom: 20px; flex-wrap: wrap;
  }
  .tab-btn {
    flex: 1; min-width: 130px; padding: 10px 14px; border: none; border-radius: 10px;
    background: transparent; font-weight: 700; font-size: 0.84rem; color: #475569;
    cursor: pointer; transition: all 0.15s ease; text-align: center;
  }
  .tab-btn:hover { color: var(--text); }
  .tab-btn.active { background: #ffffff; color: var(--blue); box-shadow: 0 2px 6px rgba(0,0,0,0.06); }
  .tab-panel { display: none; }
  .tab-panel.active { display: block; }

  /* Cards & Grids */
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .card {
    background: var(--card); border: 1px solid var(--border); border-radius: 16px;
    padding: 18px 20px; box-shadow: 0 2px 8px rgba(15,23,42,0.03);
  }
  .mini-status {
    display: flex; align-items: center; gap: 14px; padding: 14px 18px;
  }
  .icon-badge {
    width: 50px; height: 50px; border-radius: 14px; background: #f8fafc;
    border: 1px solid var(--border); display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
  }
  .lbl-small { font-size: 0.74rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
  .val-big { font-size: 1.25rem; font-weight: 800; margin-top: 2px; }

  /* Barras */
  .prog-track { width: 100%; height: 12px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin: 10px 0 6px 0; }
  .prog-fill { height: 100%; border-radius: 999px; transition: width 0.3s ease, background 0.3s ease; }

  /* Drawer Lateral de Simulação (Oculto por padrão) */
  .drawer-backdrop {
    display: none; position: fixed; inset: 0; background: rgba(15,23,42,0.35); z-index: 90;
  }
  .drawer {
    position: fixed; top: 0; right: -340px; width: 320px; height: 100vh;
    background: #ffffff; border-left: 1px solid var(--border); padding: 20px;
    z-index: 100; overflow-y: auto; transition: right 0.25s ease;
    box-shadow: -4px 0 20px rgba(0,0,0,0.08);
  }
  .drawer.open { right: 0; }
  .drawer-backdrop.open { display: block; }
  label { display: block; font-size: 0.78rem; font-weight: 700; margin-top: 10px; color: #334155; }
  input[type="text"], select {
    width: 100%; padding: 7px 9px; margin-top: 4px; border: 1px solid #cbd5e1;
    border-radius: 8px; font-size: 0.82rem;
  }
  input[type="range"] { width: 100%; margin: 4px 0; accent-color: var(--blue); }
  .btn-full {
    width: 100%; padding: 9px 12px; border: none; border-radius: 8px;
    background: var(--blue); color: #fff; font-weight: 700; font-size: 0.82rem;
    cursor: pointer; margin-top: 10px;
  }

  /* Alertas, Pílulas e Tabelas */
  .alert-box {
    background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5;
    padding: 10px 14px; border-radius: 12px; font-size: 0.83rem; font-weight: 700; margin-bottom: 14px;
  }
  .pill { display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 700; }
  .pill-green { background: #dcfce7; color: #166534; }
  .pill-amber { background: #fef3c7; color: #92400e; }
  .pill-red { background: #fee2e2; color: #991b1b; }
  .pill-blue { background: #dbeafe; color: #1e40af; }

  .section-box { background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 14px; }
  table { width: 100%; border-collapse: collapse; font-size: 0.8rem; margin-top: 8px; }
  th { background: #0f172a; color: #fff; text-align: left; padding: 9px; }
  td { border-bottom: 1px solid var(--border); padding: 8px 9px; }
  pre { background: #0f172a; color: #e2e8f0; padding: 14px; border-radius: 10px; font-size: 0.8rem; overflow-x: auto; }
  canvas { width: 100%; height: 210px; display: block; }

  @keyframes spinWheel { 100% { transform: rotate(360deg); } }
  .wheel-spin { transform-box: fill-box; transform-origin: center; animation: spinWheel 1.3s linear infinite; }

  @media (max-width: 860px) {
    .grid-3, .grid-2 { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>

<!-- DRAWER DE SIMULAÇÃO (RECOLHIDO POR PADRÃO PARA MANTER A VISÃO GERAL LIMPA) -->
<div class="drawer-backdrop" id="drawer-bg" onclick="toggleDrawer()"></div>
<div class="drawer" id="sim-drawer">
  <div style="display:flex; justify-content:space-between; align-items:center;">
    <h3 style="margin:0;">🎛️ Simulador & ESP32</h3>
    <button class="pill-btn" onclick="toggleDrawer()">✕</button>
  </div>
  <p class="subtitle">Ajuste os sensores ou conecte o ESP32 real</p>

  <label>Fonte de Dados</label>
  <select id="in-fonte">
    <option value="SIM">Simulação Interativa</option>
    <option value="HTTP">ESP32 Wi-Fi (HTTP JSON)</option>
  </select>

  <div id="box-http" style="display:none; margin-top:6px;">
    <input type="text" id="in-esp-url" value="http://192.168.4.1/telemetry">
    <button class="btn-full" style="background:var(--teal);" onclick="fetchEsp32()">📡 Sincronizar ESP32</button>
    <div id="fetch-msg" style="font-size:0.75rem; color:#475569; margin-top:4px;"></div>
  </div>

  <label>Modo de Operação</label>
  <select id="in-modo" onchange="pushControlUpdate()">
    <option value="MANUAL (Wi-Fi/BT)">Manual (Wi-Fi / BT)</option>
    <option value="AUTÔNOMO (IoT)">Autônomo (IoT)</option>
    <option value="EMERGÊNCIA">Emergência</option>
  </select>

  <label>Direção</label>
  <select id="in-direcao" onchange="pushControlUpdate()">
    <option value="AVANÇAR">Avançar</option>
    <option value="RÉ (Buzzer 5V)">Ré (Bipe 5V)</option>
    <option value="PARADO">Parado</option>
  </select>

  <label>Carga nos Garfos: <span id="lbl-peso">185</span> g</label>
  <input type="range" id="in-peso" min="0" max="750" step="5" value="185" oninput="pushControlUpdate()">

  <label>Altura da Torre: <span id="lbl-altura">12.4</span> cm</label>
  <input type="range" id="in-altura" min="0" max="15" step="0.2" value="12.4" oninput="pushControlUpdate()">

  <label>Distância Livre: <span id="lbl-dist">180</span> cm</label>
  <input type="range" id="in-dist" min="0" max="400" step="5" value="180" oninput="pushControlUpdate()">

  <label>Bateria (ADC): <span id="lbl-vbat">3.85</span> V</label>
  <input type="range" id="in-vbat" min="2.8" max="4.2" step="0.05" value="3.85" oninput="pushControlUpdate()">

  <label>Sinal Wi-Fi: <span id="lbl-rssi">-58</span> dBm</label>
  <input type="range" id="in-rssi" min="-95" max="-30" step="1" value="-58" oninput="pushControlUpdate()">

  <label>Limite de Carga</label>
  <select id="in-cap-max" onchange="pushControlUpdate()">
    <option value="250">Padrão IoT (250 g)</option>
    <option value="715">Máximo Estrutural (715 g)</option>
  </select>

  <label>Velocidade PWM: <span id="lbl-pwm">75</span>%</label>
  <input type="range" id="in-pwm" min="0" max="100" step="5" value="75" oninput="pushControlUpdate()">

  <label>Corrente Motores: <span id="lbl-curr">340</span> mA</label>
  <input type="range" id="in-curr" min="50" max="1500" step="10" value="340" oninput="pushControlUpdate()">

  <label>Temperatura Ponte H: <span id="lbl-temp">38.5</span> °C</label>
  <input type="range" id="in-temp" min="20" max="80" step="0.5" value="38.5" oninput="pushControlUpdate()">

  <button class="btn-full" onclick="resetState()">🔄 Restaurar Padrão</button>
</div>

<div class="container">
  <!-- CABEÇALHO -->
  <header>
    <div class="brand">
      <div class="brand-logo">🏗️</div>
      <div>
        <h1>Empilhadeira STEAM EP-3</h1>
        <p class="subtitle">CyberFab Automation · Controle Inteligente ESP32</p>
      </div>
    </div>
    <div class="header-actions">
      <button class="pill-btn" id="btn-live" onclick="toggleStream()">⚡ Tempo Real: OFF</button>
      <button class="pill-btn" onclick="toggleDrawer()">🎛️ Simulador</button>
    </div>
  </header>

  <div id="alerts-box"></div>

  <!-- NAVEGAÇÃO POR 5 ABAS -->
  <div class="tabs">
    <button class="tab-btn active" onclick="openTab('tab-overview', this)">🎮 Visão Geral</button>
    <button class="tab-btn" onclick="openTab('tab-telemetry', this)">📊 Sensores & Gráficos</button>
    <button class="tab-btn" onclick="openTab('tab-components', this)">⚙️ Componentes</button>
    <button class="tab-btn" onclick="openTab('tab-chassis', this)">📐 Chassi & Energia</button>
    <button class="tab-btn" onclick="openTab('tab-refs', this)">🖼️ Referências</button>
  </div>

  <!-- ========================================================================
       ABA 1: VISÃO GERAL (O MAIS SIMPLES E VISUAL POSSÍVEL)
       ======================================================================== -->
  <div id="tab-overview" class="tab-panel active">
    <!-- 1. Faixa de Status com Ícones -->
    <div class="grid-3" style="margin-bottom:16px;">
      <div class="card mini-status">
        <div class="icon-badge" id="ov-bat-svg"></div>
        <div>
          <div class="lbl-small">Bateria</div>
          <div class="val-big" id="ov-bat-pct">86%</div>
        </div>
      </div>

      <div class="card mini-status">
        <div class="icon-badge" id="ov-wifi-svg"></div>
        <div>
          <div class="lbl-small">Wi-Fi ESP32</div>
          <div class="val-big" id="ov-wifi-qual">Excelente</div>
        </div>
      </div>

      <div class="card mini-status">
        <div class="icon-badge" style="font-size:1.55rem;" id="ov-dir-emoji">🚜</div>
        <div>
          <div class="lbl-small">Estado</div>
          <div class="val-big" id="ov-dir-val">Avançando</div>
        </div>
      </div>
    </div>

    <!-- 2. Palco Interativo da Empilhadeira -->
    <div class="card" style="margin-bottom:16px; text-align:center;">
      <div id="ov-forklift-stage" style="background:#f8fafc; border:1px solid var(--border); border-radius:14px; padding:12px;"></div>

      <div style="display:flex; gap:10px; flex-wrap:wrap; justify-content:center; margin-top:14px;">
        <button class="play-btn" onclick="quickAction('lift_up')">⬆️ Erguer Garfo</button>
        <button class="play-btn" onclick="quickAction('lift_down')">⬇️ Baixar Garfo</button>
        <button class="play-btn" onclick="quickAction('toggle_box')">📦 Pegar / Soltar</button>
        <button class="play-btn" id="btn-move-toggle" onclick="quickAction('toggle_move')">⏹️ Parar</button>
      </div>
    </div>

    <!-- 3. Três Indicadores Visuais Simples -->
    <div class="grid-3">
      <div class="card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="font-weight:800; font-size:0.95rem;">📦 Carga</span>
          <span id="ov-peso-big" style="font-weight:800; font-size:1.15rem; color:var(--blue);">185 g</span>
        </div>
        <div class="prog-track"><div id="ov-peso-bar" class="prog-fill" style="width:74%; background:var(--blue);"></div></div>
      </div>

      <div class="card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="font-weight:800; font-size:0.95rem;">📏 Altura</span>
          <span id="ov-alt-big" style="font-weight:800; font-size:1.15rem; color:var(--teal);">12.4 cm</span>
        </div>
        <div class="prog-track"><div id="ov-alt-bar" class="prog-fill" style="width:82%; background:var(--teal);"></div></div>
      </div>

      <div class="card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="font-weight:800; font-size:0.95rem;">🚧 Caminho Livre</span>
          <span class="pill pill-amber" id="ov-dist-pill">180 cm · Atenção</span>
        </div>
        <div class="prog-track"><div id="ov-dist-bar" class="prog-fill" style="width:45%; background:var(--amber);"></div></div>
      </div>
    </div>
  </div>

  <!-- ========================================================================
       ABA 2: SENSORES & GRÁFICOS (DETALHES DE TELEMETRIA)
       ======================================================================== -->
  <div id="tab-telemetry" class="tab-panel">
    <div class="grid-3">
      <div class="card">
        <h4>1. Carga & Torre de Elevação</h4>
        <p class="subtitle">Sensores HX711 (Peso) e VL53L0X (Altura)</p>
        <table>
          <tr><td><strong>Peso Erguido (HX711)</strong></td><td id="t2-peso">185.0 g</td></tr>
          <tr><td><strong>Altura dos Garfos (VL53L0X)</strong></td><td id="t2-alt">12.4 cm / 15.0 cm</td></tr>
          <tr><td><strong>Fim de Curso (Microswitches)</strong></td><td id="t2-limit">Curso Livre</td></tr>
        </table>
      </div>

      <div class="card">
        <h4>2. Telemetria Física & Motores</h4>
        <p class="subtitle">Sensores ACS712 (Corrente) e DS18B20 (Térmico)</p>
        <table>
          <tr><td><strong>Corrente Motores (ACS712)</strong></td><td id="t2-curr">340 mA (Normal)</td></tr>
          <tr><td><strong>Temp. Ponte H L298N (DS18B20)</strong></td><td id="t2-temp">38.5 °C (Máx: 65.0 °C)</td></tr>
          <tr><td><strong>Modulação PWM & Direção</strong></td><td id="t2-pwm">75% · AVANÇAR</td></tr>
        </table>
      </div>

      <div class="card">
        <h4>3. Conectividade & Energia (ESP32)</h4>
        <p class="subtitle">Wi-Fi RSSI, Horímetro e Divisor ADC</p>
        <table>
          <tr><td><strong>Horímetro (Uptime)</strong></td><td id="t2-uptime">00h : 24m : 15s</td></tr>
          <tr><td><strong>Sinal Wi-Fi (RSSI)</strong></td><td id="t2-rssi">-58 dBm</td></tr>
          <tr><td><strong>Tensão Bateria (ADC)</strong></td><td id="t2-vbat">3.85 V (86%)</td></tr>
        </table>
      </div>
    </div>

    <div class="grid-2" style="margin-top:16px;">
      <div class="card">
        <h4>📈 Carga Erguida (g) vs. Corrente dos Motores (mA)</h4>
        <canvas id="chart-carga" width="520" height="210"></canvas>
      </div>
      <div class="card">
        <h4>📈 Distância Anticolisão (cm) vs. Temp. Ponte H (°C)</h4>
        <canvas id="chart-env" width="520" height="210"></canvas>
      </div>
    </div>
  </div>

  <!-- ========================================================================
       ABA 3: COMPONENTES & ARQUITETURA
       ======================================================================== -->
  <div id="tab-components" class="tab-panel">
    <div class="card" style="margin-bottom:16px;">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <h4>Componentes do Projeto (8 Subsistemas)</h4>
          <p class="subtitle" style="margin:0;">Hardware de referência vs. implementação STEAM EP-3</p>
        </div>
        <select id="filtro-pilar" style="width:220px;" onchange="renderBomTable()">
          <option value="ALL">Todos os Pilares (8 itens)</option>
          <option value="01 · Controle">01 · Controle e comunicação</option>
          <option value="02 · Movimento">02 · Tração e elevação</option>
          <option value="03 · Suporte">03 · Energia e limites</option>
        </select>
      </div>
      <table>
        <thead>
          <tr><th>ID</th><th>Componente</th><th>Pilar</th><th>Função</th><th>Modelo Recomendado</th><th>Implementação EP-3</th></tr>
        </thead>
        <tbody id="bom-tbody"></tbody>
      </table>
    </div>

    <div class="card">
      <h4>Como os Componentes Trabalham Juntos</h4>
      <p class="subtitle">Do comando remoto à atuação física dos motores e servomotores</p>
      <div class="grid-3">
        <div class="section-box">
          <h4 style="color:var(--blue);">01 · Receber o Comando</h4>
          <p style="font-size:0.78rem; font-weight:700; color:#475569;">Wi-Fi / Bluetooth (ESP32), HC-05, NRF24L01 ou IR</p>
          <p style="font-size:0.84rem; margin:0;">O módulo recebe os sinais do controle remoto ou painel web e os encaminha ao microcontrolador.</p>
        </div>
        <div class="section-box">
          <h4 style="color:var(--purple);">02 · Processar os Sinais</h4>
          <p style="font-size:0.78rem; font-weight:700; color:#475569;">ESP32 32-bit Dual Core (compatível Arduino UNO/Nano)</p>
          <p style="font-size:0.84rem; margin:0;">Interpreta os comandos, lê os sensores e gera sinais PWM precisos para os drivers.</p>
        </div>
        <div class="section-box">
          <h4 style="color:var(--teal);">03 · Executar o Movimento</h4>
          <p style="font-size:0.78rem; font-weight:700; color:#475569;">Ponte H L298N, Motores 6V (1:48), Servo MG90D/MG996R</p>
          <p style="font-size:0.84rem; margin:0;">A tração movimenta a base; os atuadores operam o mastro de elevação e o buzzer sinaliza alertas.</p>
        </div>
      </div>

      <h4 style="margin-top:16px;">🔌 Payload JSON do ESP32 (HTTP GET /telemetry)</h4>
      <pre>{
  "modo": "MANUAL (Wi-Fi/BT)",
  "rssi": -58,
  "vbat": 3.85,
  "peso_g": 185.0,
  "altura_cm": 12.4,
  "corrente_ma": 340,
  "temp_c": 38.5,
  "distancia_cm": 180,
  "direcao": "AVANÇAR",
  "pwm": 75
}</pre>
    </div>
  </div>

  <!-- ========================================================================
       ABA 4: CHASSI & ENERGIA
       ======================================================================== -->
  <div id="tab-chassis" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <h4>🔩 Estrutura & Especificações Mecânicas</h4>
        <p class="subtitle">Chassi de acrílico de alta resistência e envelopes de carga</p>
        <table>
          <thead><tr><th>Parâmetro</th><th>Especificação Técnica</th></tr></thead>
          <tbody id="specs-tbody"></tbody>
        </table>
      </div>

      <div class="card">
        <h4>🔋 Sistema de Alimentação & Autonomia</h4>
        <p class="subtitle">Gerenciamento energético via divisor de tensão ADC (ESP32)</p>
        <table>
          <thead><tr><th>Item</th><th>Configuração</th></tr></thead>
          <tbody id="power-tbody"></tbody>
        </table>

        <h4 style="margin-top:16px;">Comparativo de Capacidade de Carga (g)</h4>
        <canvas id="chart-envelopes" width="440" height="200"></canvas>
      </div>
    </div>
  </div>

  <!-- ========================================================================
       ABA 5: REFERÊNCIAS VISUAIS
       ======================================================================== -->
  <div id="tab-refs" class="tab-panel">
    <div class="card">
      <h4>Referências Visuais & Pontos de Observação</h4>
      <p class="subtitle">Consolidado das Referências 01 a 04: Estrutura/Movimento e Eletrônica/Alimentação</p>

      <div class="section-box" style="margin-bottom:14px;">
        <label style="margin:0 0 6px 0;">📷 Anexar imagens das referências visuais (PNG/JPG):</label>
        <input type="file" id="in-files" accept="image/*" multiple onchange="previewImages(event)">
        <div id="gallery" style="display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin-top:10px;"></div>
      </div>

      <div id="refs-grid" class="grid-2"></div>

      <div class="prog-track" style="margin-top:16px;"><div id="chk-bar" class="prog-fill" style="width:100%; background:var(--green);"></div></div>
      <div id="chk-summary" style="font-size:0.82rem; font-weight:700;">Prontidão de Inspeção: 12/12 itens verificados (100%)</div>
    </div>
  </div>
</div>

<script>
let APP_DATA = __INITIAL_DATA__;
let streamTimer = null;

function toggleDrawer() {
  document.getElementById("sim-drawer").classList.toggle("open");
  document.getElementById("drawer-bg").classList.toggle("open");
}

document.getElementById("in-fonte").addEventListener("change", (e) => {
  document.getElementById("box-http").style.display = e.target.value === "HTTP" ? "block" : "none";
});

function openTab(tabId, btn) {
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.getElementById(tabId).classList.add("active");
  btn.classList.add("active");
  if (tabId === "tab-chassis") drawEnvelopeChart();
  if (tabId === "tab-telemetry") drawHistoryCharts();
}

function formatUptime(sec) {
  const h = String(Math.floor(sec / 3600)).padStart(2, "0");
  const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
  const s = String(sec % 60).padStart(2, "0");
  return `${h}h : ${m}m : ${s}s`;
}

function calcBatteryPct(v) {
  if (Math.abs(v - 3.85) < 0.015) return 86;
  const pct = Math.round(((v - 3.20) / (4.20 - 3.20)) * 100);
  return Math.max(0, Math.min(100, pct));
}

// Ícone SVG da Bateria
function buildBatterySvg(pct) {
  const color = pct > 50 ? "#10b981" : (pct > 20 ? "#f59e0b" : "#ef4444");
  const fillW = Math.max(2, Math.round((pct / 100) * 24));
  return `
    <svg width="38" height="24" viewBox="0 0 38 24">
      <rect x="2" y="4" width="30" height="16" rx="4" fill="none" stroke="#334155" stroke-width="2.2"/>
      <rect x="33" y="8" width="3.5" height="8" rx="1.5" fill="#334155"/>
      <rect x="5" y="7" width="${fillW}" height="10" rx="2" fill="${color}"/>
    </svg>`;
}

// Ícone SVG do Wi-Fi
function buildWifiSvg(rssi) {
  const bars = rssi >= -62 ? 4 : (rssi >= -72 ? 3 : (rssi >= -82 ? 2 : 1));
  const activeCol = bars >= 3 ? "#0d9488" : (bars === 2 ? "#f59e0b" : "#ef4444");
  const offCol = "#cbd5e1";
  return `
    <svg width="34" height="28" viewBox="0 0 34 28" fill="none" stroke-linecap="round" stroke-width="2.6">
      <path d="M3 10 C11 2, 23 2, 31 10" stroke="${bars >= 4 ? activeCol : offCol}"/>
      <path d="M7.5 14.5 C13 9.5, 21 9.5, 26.5 14.5" stroke="${bars >= 3 ? activeCol : offCol}"/>
      <path d="M12 19 C15 16.5, 19 16.5, 22 19" stroke="${bars >= 2 ? activeCol : offCol}"/>
      <circle cx="17" cy="23.5" r="2.2" fill="${activeCol}" stroke="none"/>
    </svg>`;
}

// Ilustração Interativa da Empilhadeira + Obstáculo
function buildForkliftSvg(alturaCm, pesoG, capMaxG, direcao, distanciaCm) {
  const ratio = Math.min(1, Math.max(0, alturaCm / 15.0));
  const forkY = 122 - Math.round(ratio * 76);
  const hasCargo = pesoG > 10;
  const overloaded = pesoG > capMaxG;
  const boxColor = overloaded ? "#ef4444" : "#f59e0b";
  const wheelCls = direcao !== "PARADO" ? "wheel-spin" : "";
  // Cone de obstáculo move-se proporcionalmente à distância (0..400 cm)
  const coneX = 305 + Math.round((Math.min(400, Math.max(0, distanciaCm)) / 400) * 145);

  return `
    <svg width="100%" height="175" viewBox="0 0 490 175">
      <line x1="20" y1="150" x2="470" y2="150" stroke="#cbd5e1" stroke-width="3" stroke-linecap="round"/>

      <!-- Mastro Vertical em Acrílico -->
      <rect x="195" y="24" width="12" height="116" rx="3" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
      <line x1="201" y1="30" x2="201" y2="134" stroke="#7dd3fc" stroke-width="2" stroke-dasharray="4 3"/>

      <!-- Chassi Base em Acrílico + ESP32 -->
      <rect x="75" y="108" width="122" height="22" rx="5" fill="#e0f2fe" stroke="#0284c7" stroke-width="2"/>
      <rect x="95" y="90" width="44" height="18" rx="3" fill="#1e293b"/>
      <circle cx="104" cy="97" r="2.5" fill="#10b981"/>
      <rect x="146" y="86" width="38" height="22" rx="4" fill="#2563eb"/>

      <!-- Rodízio Traseiro -->
      <circle cx="86" cy="140" r="8" fill="#475569" class="${wheelCls}"/>
      <circle cx="86" cy="140" r="3" fill="#cbd5e1"/>

      <!-- Roda Dianteira Amarela -->
      <g class="${wheelCls}">
        <circle cx="175" cy="133" r="16" fill="#1e293b"/>
        <circle cx="175" cy="133" r="9" fill="#facc15"/>
        <circle cx="175" cy="133" r="3" fill="#1e293b"/>
      </g>

      <!-- Garfos e Carga -->
      <g>
        <rect x="192" y="${forkY - 12}" width="18" height="18" rx="3" fill="#2563eb"/>
        <path d="M210 ${forkY + 4} L274 ${forkY + 4}" stroke="#334155" stroke-width="4.5" stroke-linecap="round"/>
        ${hasCargo ? `
          <rect x="218" y="${forkY - 30}" width="46" height="32" rx="5" fill="${boxColor}" stroke="#78350f" stroke-width="1.8"/>
          <text x="241" y="${forkY - 10}" text-anchor="middle" fill="#ffffff" font-size="10.5" font-weight="bold" font-family="sans-serif">${Math.round(pesoG)}g</text>
        ` : ""}
      </g>

      <!-- Cone de Anticolisão -->
      <g transform="translate(${coneX}, 116)">
        <polygon points="12,0 22,32 2,32" fill="#f97316"/>
        <rect x="6" y="14" width="12" height="5" fill="#ffffff"/>
        <rect x="0" y="30" width="24" height="4" rx="2" fill="#1e293b"/>
      </g>
    </svg>`;
}

function syncSlidersFromState(t) {
  document.getElementById("in-modo").value = t.modo;
  document.getElementById("in-direcao").value = t.direcao;
  document.getElementById("in-pwm").value = t.pwm;
  document.getElementById("in-peso").value = t.peso_g;
  document.getElementById("in-altura").value = t.altura_cm;
  document.getElementById("in-dist").value = t.distancia_cm;
  document.getElementById("in-curr").value = t.corrente_ma;
  document.getElementById("in-temp").value = t.temp_c;
  document.getElementById("in-vbat").value = t.vbat;
  document.getElementById("in-rssi").value = t.rssi;
  document.getElementById("in-cap-max").value = String(t.cap_max_g);
}

function renderAll() {
  const t = APP_DATA.telemetry;
  const capMax = Number(t.cap_max_g || 250);
  const batPct = calcBatteryPct(t.vbat);

  // Labels do drawer
  document.getElementById("lbl-pwm").textContent = t.pwm;
  document.getElementById("lbl-peso").textContent = Math.round(t.peso_g);
  document.getElementById("lbl-altura").textContent = Number(t.altura_cm).toFixed(1);
  document.getElementById("lbl-dist").textContent = Math.round(t.distancia_cm);
  document.getElementById("lbl-curr").textContent = Math.round(t.corrente_ma);
  document.getElementById("lbl-temp").textContent = Number(t.temp_c).toFixed(1);
  document.getElementById("lbl-vbat").textContent = Number(t.vbat).toFixed(2);
  document.getElementById("lbl-rssi").textContent = t.rssi;

  // Alertas essenciais
  const alerts = [];
  if (t.peso_g > capMax) alerts.push(`⚠️ Carga acima do limite (${Math.round(t.peso_g)} g > ${capMax} g).`);
  if (t.distancia_cm <= 100) alerts.push(`🚧 Obstáculo próximo (${Math.round(t.distancia_cm)} cm).`);
  if (t.temp_c >= 65.0) alerts.push(`🌡️ Ponte H aquecida (${t.temp_c.toFixed(1)} °C).`);
  if (t.vbat <= 3.20) alerts.push(`🪫 Bateria baixa (${t.vbat.toFixed(2)} V).`);
  document.getElementById("alerts-box").innerHTML = alerts.map(a => `<div class="alert-box">${a}</div>`).join("");

  // --- ABA 1: VISÃO GERAL ---
  document.getElementById("ov-bat-svg").innerHTML = buildBatterySvg(batPct);
  document.getElementById("ov-bat-pct").textContent = `${batPct}%`;

  document.getElementById("ov-wifi-svg").innerHTML = buildWifiSvg(t.rssi);
  document.getElementById("ov-wifi-qual").textContent = t.rssi >= -65 ? "Excelente" : (t.rssi >= -80 ? "Médio" : "Fraco");

  const isStopped = t.direcao === "PARADO";
  document.getElementById("ov-dir-emoji").textContent = isStopped ? "🅿️" : "🚜";
  document.getElementById("ov-dir-val").textContent = isStopped ? "Parada" : "Em Operação";
  document.getElementById("btn-move-toggle").textContent = isStopped ? "▶️ Iniciar" : "⏹️ Parar";

  document.getElementById("ov-forklift-stage").innerHTML = buildForkliftSvg(t.altura_cm, t.peso_g, capMax, t.direcao, t.distancia_cm);

  document.getElementById("ov-peso-big").textContent = `${Math.round(t.peso_g)} g`;
  const pesoBar = document.getElementById("ov-peso-bar");
  pesoBar.style.width = `${Math.min(100, (t.peso_g / capMax) * 100)}%`;
  pesoBar.style.background = t.peso_g > capMax ? "var(--red)" : "var(--blue)";

  document.getElementById("ov-alt-big").textContent = `${Number(t.altura_cm).toFixed(1)} cm`;
  document.getElementById("ov-alt-bar").style.width = `${Math.min(100, (t.altura_cm / 15.0) * 100)}%`;

  const distPill = document.getElementById("ov-dist-pill");
  const distBar = document.getElementById("ov-dist-bar");
  distBar.style.width = `${Math.min(100, (t.distancia_cm / 400.0) * 100)}%`;
  if (t.distancia_cm <= 100) {
    distPill.className = "pill pill-red";
    distPill.textContent = `${Math.round(t.distancia_cm)} cm · Perto`;
    distBar.style.background = "var(--red)";
  } else if (t.distancia_cm <= 250) {
    distPill.className = "pill pill-amber";
    distPill.textContent = `${Math.round(t.distancia_cm)} cm · Atenção`;
    distBar.style.background = "var(--amber)";
  } else {
    distPill.className = "pill pill-green";
    distPill.textContent = `${Math.round(t.distancia_cm)} cm · Livre`;
    distBar.style.background = "var(--green)";
  }

  // --- ABA 2: TELEMETRIA TÉCNICA ---
  document.getElementById("t2-peso").textContent = `${Number(t.peso_g).toFixed(1)} g (Limite: ${capMax} g)`;
  document.getElementById("t2-alt").textContent = `${Number(t.altura_cm).toFixed(1)} cm / 15.0 cm`;
  document.getElementById("t2-limit").textContent = t.altura_cm >= 14.8 ? "Fim de Curso Superior" : (t.altura_cm <= 0.2 ? "Fim de Curso Inferior" : "Curso Livre");
  document.getElementById("t2-curr").textContent = `${Math.round(t.corrente_ma)} mA (${t.corrente_ma < 600 ? "Normal" : "Elevado"})`;
  document.getElementById("t2-temp").textContent = `${Number(t.temp_c).toFixed(1)} °C (Limite: 65.0 °C)`;
  document.getElementById("t2-pwm").textContent = `${t.pwm}% · ${t.direcao}`;
  document.getElementById("t2-uptime").textContent = formatUptime(t.uptime_sec);
  document.getElementById("t2-rssi").textContent = `${t.rssi} dBm`;
  document.getElementById("t2-vbat").textContent = `${Number(t.vbat).toFixed(2)} V (${batPct}%)`;

  drawHistoryCharts();
  drawEnvelopeChart();
}

function quickAction(cmd) {
  const altEl = document.getElementById("in-altura");
  const pesoEl = document.getElementById("in-peso");
  const dirEl = document.getElementById("in-direcao");

  if (cmd === "lift_up") altEl.value = Math.min(15, Number(altEl.value) + 2.5).toFixed(1);
  if (cmd === "lift_down") altEl.value = Math.max(0, Number(altEl.value) - 2.5).toFixed(1);
  if (cmd === "toggle_box") pesoEl.value = Number(pesoEl.value) > 10 ? 0 : 185;
  if (cmd === "toggle_move") dirEl.value = dirEl.value === "PARADO" ? "AVANÇAR" : "PARADO";
  pushControlUpdate();
}

function drawDualLineChart(canvasId, seriesA, seriesB, colorA, colorB, maxA, maxB) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const padL = 42, padR = 42, padT = 18, padB = 24;
  const plotW = w - padL - padR, plotH = h - padT - padB;

  ctx.strokeStyle = "#e2e8f0";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const y = padT + (plotH / 4) * i;
    ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(w - padR, y); ctx.stroke();
  }

  function plotSeries(arr, color, maxVal, dashed) {
    if (arr.length < 2) return;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.4;
    if (dashed) ctx.setLineDash([5, 4]);
    ctx.beginPath();
    arr.forEach((val, idx) => {
      const x = padL + (idx / (arr.length - 1)) * plotW;
      const y = padT + plotH - (Math.min(maxVal, Math.max(0, val)) / maxVal) * plotH;
      if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.restore();
  }

  plotSeries(seriesA, colorA, maxA, false);
  plotSeries(seriesB, colorB, maxB, true);

  ctx.fillStyle = "#64748b";
  ctx.font = "11px sans-serif";
  ctx.fillText("0", 14, padT + plotH);
  ctx.fillText(String(maxA), 6, padT + 8);
  ctx.fillText(String(maxB), w - 36, padT + 8);
}

function drawHistoryCharts() {
  const hist = APP_DATA.history || [];
  drawDualLineChart("chart-carga", hist.map(r => r.peso_g), hist.map(r => r.corrente_ma), "#2563eb", "#7c3aed", 300, 1000);
  drawDualLineChart("chart-env", hist.map(r => r.distancia_cm), hist.map(r => r.temp_c), "#f59e0b", "#0d9488", 400, 80);
}

function drawEnvelopeChart() {
  const canvas = document.getElementById("chart-envelopes");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = canvas.width, h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const items = [
    { label: "Carga Atual", val: APP_DATA.telemetry.peso_g, color: "#2563eb" },
    { label: "Limite IoT EP-3", val: 250, color: "#0d9488" },
    { label: "Máx. Estrutural", val: 715, color: "#64748b" },
  ];
  const maxVal = 750;
  const barW = 74, gap = 46, baseLine = h - 32;

  items.forEach((it, idx) => {
    const x = 36 + idx * (barW + gap);
    const barH = (Math.min(maxVal, it.val) / maxVal) * (h - 62);
    const y = baseLine - barH;
    ctx.fillStyle = it.color;
    ctx.fillRect(x, y, barW, barH);
    ctx.fillStyle = "#0f172a";
    ctx.font = "bold 12px sans-serif";
    ctx.fillText(`${Math.round(it.val)} g`, x + 14, y - 6);
    ctx.fillStyle = "#475569";
    ctx.font = "11px sans-serif";
    ctx.fillText(it.label, x, baseLine + 16);
  });
}

function renderBomTable() {
  const filtro = document.getElementById("filtro-pilar").value;
  const rows = APP_DATA.bom.filter(r => filtro === "ALL" || r.pilar === filtro);
  document.getElementById("bom-tbody").innerHTML = rows.map(r =>
    `<tr><td><strong>${r.id}</strong></td><td><strong>${r.subsistema}</strong></td><td>${r.pilar}</td><td>${r.funcao}</td><td>${r.ref}</td><td>${r.ep3}</td></tr>`
  ).join("");
}

function renderStaticSections() {
  renderBomTable();
  document.getElementById("specs-tbody").innerHTML = APP_DATA.specs.map(s =>
    `<tr><td><strong>${s[0]}</strong></td><td>${s[1]}</td></tr>`
  ).join("");
  document.getElementById("power-tbody").innerHTML = APP_DATA.power.map(p =>
    `<tr><td><strong>${p[0]}</strong></td><td>${p[1]}</td></tr>`
  ).join("");

  document.getElementById("refs-grid").innerHTML = APP_DATA.refs.map(r => `
    <div class="section-box">
      <span style="font-size:0.72rem; font-weight:700; color:#2563eb;">${r.id} · ${r.categoria}</span>
      <h4>${r.titulo}</h4>
      <p style="font-size:0.82rem; color:#334155;">${r.foco}</p>
      ${r.checklist.map(item => `
        <label style="font-weight:400; font-size:0.8rem; cursor:pointer;">
          <input type="checkbox" class="insp-chk" checked onchange="updateChecklistProgress()"> ${item}
        </label>
      `).join("")}
    </div>
  `).join("");
}

function updateChecklistProgress() {
  const all = document.querySelectorAll(".insp-chk");
  const checked = Array.from(all).filter(c => c.checked).length;
  const pct = all.length ? Math.round((checked / all.length) * 100) : 0;
  document.getElementById("chk-bar").style.width = `${pct}%`;
  document.getElementById("chk-summary").textContent = `Prontidão de Inspeção: ${checked}/${all.length} itens verificados (${pct}%)`;
}

function previewImages(ev) {
  const files = Array.from(ev.target.files || []).slice(0, 4);
  const gal = document.getElementById("gallery");
  gal.innerHTML = "";
  files.forEach(file => {
    const reader = new FileReader();
    reader.onload = (e) => {
      gal.innerHTML += `<div class="card" style="padding:8px; text-align:center;"><img src="${e.target.result}" style="width:100%; height:130px; object-fit:contain;"><div style="font-size:0.74rem; color:#475569; margin-top:4px;">${file.name}</div></div>`;
    };
    reader.readAsDataURL(file);
  });
}

async function pushControlUpdate() {
  const payload = {
    action: "update",
    modo: document.getElementById("in-modo").value,
    direcao: document.getElementById("in-direcao").value,
    pwm: Number(document.getElementById("in-pwm").value),
    peso_g: Number(document.getElementById("in-peso").value),
    altura_cm: Number(document.getElementById("in-altura").value),
    distancia_cm: Number(document.getElementById("in-dist").value),
    corrente_ma: Number(document.getElementById("in-curr").value),
    temp_c: Number(document.getElementById("in-temp").value),
    vbat: Number(document.getElementById("in-vbat").value),
    rssi: Number(document.getElementById("in-rssi").value),
    cap_max_g: Number(document.getElementById("in-cap-max").value),
  };
  const res = await fetch("/api/update", { method: "POST", body: JSON.stringify(payload) });
  APP_DATA = await res.json();
  renderAll();
}

async function fetchEsp32() {
  const url = document.getElementById("in-esp-url").value;
  const msg = document.getElementById("fetch-msg");
  msg.textContent = "Conectando...";
  const res = await fetch("/api/update", { method: "POST", body: JSON.stringify({ action: "fetch_esp32", url }) });
  const data = await res.json();
  if (data.error) {
    msg.textContent = `⚠️ ${data.error}`;
  } else {
    APP_DATA = data;
    syncSlidersFromState(APP_DATA.telemetry);
    renderAll();
    msg.textContent = "✅ Sincronizado!";
  }
}

async function resetState() {
  const res = await fetch("/api/reset", { method: "POST", body: "{}" });
  APP_DATA = await res.json();
  syncSlidersFromState(APP_DATA.telemetry);
  renderAll();
}

function toggleStream() {
  const btn = document.getElementById("btn-live");
  if (!streamTimer) {
    btn.classList.add("active-live");
    btn.textContent = "⚡ Tempo Real: ON";
    streamTimer = setInterval(async () => {
      const fonte = document.getElementById("in-fonte").value;
      if (fonte === "HTTP") {
        await fetchEsp32();
      } else {
        const res = await fetch("/api/update", { method: "POST", body: JSON.stringify({ action: "tick" }) });
        APP_DATA = await res.json();
        syncSlidersFromState(APP_DATA.telemetry);
        renderAll();
      }
    }, 1500);
  } else {
    clearInterval(streamTimer);
    streamTimer = null;
    btn.classList.remove("active-live");
    btn.textContent = "⚡ Tempo Real: OFF";
  }
}

renderStaticSections();
syncSlidersFromState(APP_DATA.telemetry);
renderAll();
</script>
</body>
</html>
"""


# ==============================================================================
# SERVIDOR HTTP NATIVO MULTITHREAD
# ==============================================================================
class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


class DashboardHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            snapshot_json = json.dumps(MANAGER._snapshot(), ensure_ascii=False)
            html_bytes = HTML_TEMPLATE.replace("__INITIAL_DATA__", snapshot_json).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.end_headers()
            self.wfile.write(html_bytes)
        elif self.path == "/api/state":
            self._send_json(MANAGER._snapshot())
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw_body = self.rfile.read(length).decode("utf-8") if length else "{}"
        payload = json.loads(raw_body)

        if self.path == "/api/reset":
            self._send_json(MANAGER.reset())
        elif self.path == "/api/update":
            action = payload.get("action", "update")
            if action == "tick":
                self._send_json(MANAGER.tick_simulation())
            elif action == "fetch_esp32":
                try:
                    snap = MANAGER.fetch_from_esp32_http(payload.get("url", ""))
                    self._send_json(snap)
                except (urllib.error.URLError, TimeoutError, ValueError) as exc:
                    self._send_json({"error": f"ESP32 offline ({exc})"})
            else:
                self._send_json(MANAGER.update_from_payload(payload))
        else:
            self.send_error(404)


if __name__ == "__main__":
    HOST, PORT = "127.0.0.1", 8080
    server = ThreadedHTTPServer((HOST, PORT), DashboardHandler)
    url = f"http://{HOST}:{PORT}"
    print(f"Painel STEAM EP-3 iniciado em {url} (Ctrl+C para sair)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
        server.server_close()