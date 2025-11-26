# main.py
import time
import ujson as json
import network
from machine import Pin
import dht

# Jika menggunakan Microdot: from microdot import Microdot, Response, send_file
# Pastikan kamu sudah menginstall micropython-microdot library (lihat instruksi di bawah)
from microdot import Microdot, Response, send_file

# --- Konfigurasi WiFi ---
WIFI_SSID = "Hotspot-SMK"
WIFI_PASS = ""

# --- Inisialisasi sensor DHT11 di GPIO 4 ---
sensor = dht.DHT11(Pin(4))

# --- Koneksi WiFi ---
def connect_wifi(ssid, password, timeout=15):
    wlan = network.WLAN(network.STA_IF)
    if not wlan.active():
        wlan.active(True)
    if not wlan.isconnected():
        print("Menghubungkan ke WiFi:", ssid)
        wlan.connect(ssid, password)
        start = time.time()
        while not wlan.isconnected():
            if time.time() - start > timeout:
                raise RuntimeError("Gagal konek ke WiFi (timeout).")
            time.sleep(1)
    print("Terhubung. IP:", wlan.ifconfig()[0])
    return wlan.ifconfig()[0]

# --- Baca sensor, bungkus exception ---
def read_sensor():
    try:
        sensor.measure()
        suhu = sensor.temperature()
        lembab = sensor.humidity()
        ts = time.time()
        return {"temperature": suhu, "humidity": lembab, "ts": ts}
    except Exception as e:
        return {"error": str(e), "ts": time.time()}

# --- Microdot app ---
app = Microdot()
Response.default_content_type = 'application/json'

# Endpoint data (dipanggil oleh dashboard)
@app.route('/data')
def data(request):
    d = read_sensor()
    # Tambahkan header CORS agar bisa dipanggil dari domain lain
    body = json.dumps(d)
    return Response(body, headers={'Access-Control-Allow-Origin': '*'})

# Serve index.html (jika ada di filesystem)
@app.route('/')
def index(request):
    try:
        # send_file akan mencari file di filesystem ESP32
        return send_file('templates/index.html')
    except Exception:
        # Jika tidak ada file, kembalikan pesan sederhana
        html = "<h3>Smart Monitoring Suhu & Kelembapan</h3><p>File index.html tidak ditemukan di filesystem.</p>"
        return Response(html, content_type='text/html', headers={'Access-Control-Allow-Origin': '*'})

# Optional: route to serve any static files di /static/<name>
@app.route('/static/<path>')
def static_file(request, path):
    try:
        return send_file(path)
    except Exception:
        return Response(json.dumps({"error": "file not found"}), status=404, headers={'Access-Control-Allow-Origin': '*'})

# --- Mulai semuanya ---
def main():
    try:
        ip = connect_wifi(WIFI_SSID, WIFI_PASS)
    except Exception as e:
        print("WiFi error:", e)
        return

    # Jalankan web server pada host 0.0.0.0 port 80
    try:
        print("Menjalankan Microdot di http://%s:80" % ip)
        # jika memori terbatas, gunakan debug=False
        app.run(host='0.0.0.0', port=80, debug=False)
    except Exception as e:
        print("Error menjalankan server:", e)

if __name__ == '__main__':
    main()
