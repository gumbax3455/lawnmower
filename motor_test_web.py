from flask import Flask, request, jsonify, render_template_string
from gpiozero import PWMOutputDevice
import atexit

app = Flask(__name__)

# BTS7960 PWM Pins (BCM numbering)
# frequency=1000Hz is clean and quiet for BTS7960 drivers
motors = {
    "cutting": {
        "r": PWMOutputDevice(12, frequency=1000, initial_value=0),
        "l": PWMOutputDevice(18, frequency=1000, initial_value=0),
    },
    "left": {
        "r": PWMOutputDevice(15, frequency=1000, initial_value=0),
        "l": PWMOutputDevice(14, frequency=1000, initial_value=0),
    },
    "right": {
        "r": PWMOutputDevice(13, frequency=1000, initial_value=0),
        "l": PWMOutputDevice(19, frequency=1000, initial_value=0),
    },
}

def set_motor(name: str, speed: float):
    """
    speed: -1.0 to +1.0
    Positive -> RPWM active, LPWM 0
    Negative -> LPWM active, RPWM 0
    Zero     -> Both 0
    """
    speed = max(-1.0, min(1.0, float(speed)))
    m = motors[name]
    if speed > 0:
        m["l"].value = 0
        m["r"].value = speed
    elif speed < 0:
        m["r"].value = 0
        m["l"].value = abs(speed)
    else:
        m["r"].value = 0
        m["l"].value = 0

def stop_all():
    for name in motors:
        set_motor(name, 0)

atexit.register(stop_all)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mower 3-Motor Bench Test</title>
<style>
  body {
    font-family: system-ui, -apple-system, sans-serif;
    background: #121417;
    color: #e4e7eb;
    margin: 0;
    padding: 16px;
    max-width: 640px;
    margin-inline: auto;
  }
  h1 { font-size: 1.3rem; margin-bottom: 12px; }
  .estop {
    width: 100%;
    padding: 18px;
    font-size: 1.2rem;
    font-weight: 700;
    background: #dc2626;
    color: #fff;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    margin-bottom: 18px;
  }
  .estop:active { background: #991b1b; }
  .card {
    background: #1e2228;
    border: 1px solid #2e343d;
    border-radius: 10px;
    padding: 14px;
    margin-bottom: 14px;
  }
  .card.cutting { border-color: #d97706; }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
  }
  .title { font-weight: 600; font-size: 1.05rem; }
  .pins { font-size: 0.8rem; color: #9ca3af; }
  .val { font-family: monospace; font-size: 1rem; font-weight: 700; }
  input[type=range] {
    width: 100%;
    height: 32px;
    margin: 6px 0 10px 0;
  }
  .btn-row {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 8px;
  }
  button.ctrl {
    padding: 10px;
    border-radius: 7px;
    border: 1px solid #374151;
    background: #2b313a;
    color: #f3f4f6;
    font-weight: 600;
    cursor: pointer;
  }
  button.ctrl:active { background: #4b5563; }
  button.stop-btn { background: #3f2222; border-color: #7f1d1d; }
  .drive-both {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 8px;
    margin-top: 8px;
  }
</style>
</head>
<body>
  <h1>Mower 3-Motor Test Panel</h1>
  <button class="estop" onclick="stopAll()">STOP ALL MOTORS</button>

  <!-- Left Drive -->
  <div class="card">
    <div class="header">
      <div>
        <div class="title">Left Driving Motor</div>
        <div class="pins">PWM-R: GPIO 15 | PWM-L: GPIO 14</div>
      </div>
      <div class="val" id="val-left">0%</div>
    </div>
    <input type="range" id="slider-left" min="-100" max="100" value="0"
           oninput="updateMotor('left', this.value)">
    <div class="btn-row">
      <button class="ctrl" onclick="setSlider('left', -40)">Rev 40%</button>
      <button class="ctrl stop-btn" onclick="setSlider('left', 0)">Stop</button>
      <button class="ctrl" onclick="setSlider('left', 40)">Fwd 40%</button>
    </div>
  </div>

  <!-- Right Drive -->
  <div class="card">
    <div class="header">
      <div>
        <div class="title">Right Driving Motor</div>
        <div class="pins">PWM-R: GPIO 13 | PWM-L: GPIO 19</div>
      </div>
      <div class="val" id="val-right">0%</div>
    </div>
    <input type="range" id="slider-right" min="-100" max="100" value="0"
           oninput="updateMotor('right', this.value)">
    <div class="btn-row">
      <button class="ctrl" onclick="setSlider('right', -40)">Rev 40%</button>
      <button class="ctrl stop-btn" onclick="setSlider('right', 0)">Stop</button>
      <button class="ctrl" onclick="setSlider('right', 40)">Fwd 40%</button>
    </div>
  </div>

  <!-- Cutting Motor -->
  <div class="card cutting">
    <div class="header">
      <div>
        <div class="title">Cutting Motor (No Blade!)</div>
        <div class="pins">PWM-R: GPIO 12 | PWM-L: GPIO 18</div>
      </div>
      <div class="val" id="val-cutting">0%</div>
    </div>
    <input type="range" id="slider-cutting" min="-100" max="100" value="0"
           oninput="updateMotor('cutting', this.value)">
    <div class="btn-row">
      <button class="ctrl" onclick="setSlider('cutting', -30)">PWM-L 30%</button>
      <button class="ctrl stop-btn" onclick="setSlider('cutting', 0)">Stop</button>
      <button class="ctrl" onclick="setSlider('cutting', 30)">PWM-R 30%</button>
    </div>
  </div>

  <!-- Synced Drive Test -->
  <div class="card">
    <div class="header">
      <div class="title">Both Drive Motors Synced</div>
    </div>
    <div class="drive-both">
      <button class="ctrl" onclick="driveBoth(-40)">Both Rev 40%</button>
      <button class="ctrl stop-btn" onclick="driveBoth(0)">Stop Drive</button>
      <button class="ctrl" onclick="driveBoth(40)">Both Fwd 40%</button>
    </div>
  </div>

<script>
  function sendCommand(payload) {
    fetch('/set', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
  }

  function updateMotor(motor, pct) {
    document.getElementById('val-' + motor).textContent = pct + '%';
    sendCommand({ [motor]: Number(pct) / 100.0 });
  }

  function setSlider(motor, pct) {
    document.getElementById('slider-' + motor).value = pct;
    updateMotor(motor, pct);
  }

  function driveBoth(pct) {
    document.getElementById('slider-left').value = pct;
    document.getElementById('slider-right').value = pct;
    document.getElementById('val-left').textContent = pct + '%';
    document.getElementById('val-right').textContent = pct + '%';
    sendCommand({ left: pct / 100.0, right: pct / 100.0 });
  }

  function stopAll() {
    ['left', 'right', 'cutting'].forEach(m => {
      document.getElementById('slider-' + m).value = 0;
      document.getElementById('val-' + m).textContent = '0%';
    });
    fetch('/stop', { method: 'POST' });
  }
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/set", methods=["POST"])
def set_motors():
    data = request.get_json(silent=True) or {}
    for name in ("left", "right", "cutting"):
        if name in data:
            set_motor(name, data[name])
    return jsonify({"status": "ok"})

@app.route("/stop", methods=["POST"])
def emergency_stop():
    stop_all()
    return jsonify({"status": "stopped"})

if __name__ == "__main__":
    try:
        app.run(host="0.0.0.0", port=5000, debug=False)
    finally:
        stop_all()
