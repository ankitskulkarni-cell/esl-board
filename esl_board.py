import network
import socket
import time
import urequests
from machine import I2C, Pin
from lcd_api import LcdApi
from i2c_lcd import I2cLcd

# ================= WIFI (INTERNET) =================
WIFI_SSID = ""
WIFI_PASS = ""

sta = network.WLAN(network.STA_IF)
sta.active(True)
sta.connect(WIFI_SSID, WIFI_PASS)

print("Connecting to Internet...")
while not sta.isconnected():
    time.sleep(1)

print("Internet connected:", sta.ifconfig())

# ================= ESP32 ACCESS POINT =================
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid="ESL-BOARD", password="12345678")

while not ap.active():
    pass

# ================= LCD INIT =================
I2C_ADDR = 0x27   # change to 0x3F if required
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)
lcd = I2cLcd(i2c, I2C_ADDR, 2, 16)

def format_style(item, price, stock):
    item = item[:10]
    line1 = "[{}]".format(item)
    line1 += " " * (16 - len(line1))

    line2 = "₹{} | {} pcs".format(price, stock)
    line2 = line2[:16]
    line2 += " " * (16 - len(line2))
    return line1, line2

def get_value(query, key, default):
    try:
        return query.split(key + "=")[1].split("&")[0].replace("+", " ")
    except:
        return default

# ================= THINGSPEAK =================
def send_to_thingspeak(item, price, stock):
    url = (
        "http://api.thingspeak.com/update?"
        "api_key=YOUR_API_KEY"
        "&field1={}&field2={}&field3={}"
    ).format(item, price, stock)

    headers = {"User-Agent": "ESP32"}

    try:
        r = urequests.get(url, headers=headers)
        print("ThingSpeak response:", r.text)
        r.close()
        time.sleep(20)   # rate limit
    except Exception as e:
        print("ThingSpeak error:", e)

# ================= STARTUP =================
lcd.clear()
lcd.putstr("ESL SYSTEM\nStarting...")
time.sleep(2)

lcd.clear()
lcd.putstr("WiFi: ESL-BOARD")

# ================= SHELF DATA =================
items = [
    {"item": "EMPTY", "price": "-", "stock": "-"},
    {"item": "EMPTY", "price": "-", "stock": "-"},
    {"item": "EMPTY", "price": "-", "stock": "-"}
]

current_index = 0

# ================= HTML PAGE =================
html = """<!DOCTYPE html>
<html>
<head>
<title>ESL Controller</title>
<meta http-equiv="Cache-Control" content="no-store" />
<style>
body { font-family: Arial; }
.box {
  border: 1px solid #333;
  padding: 10px;
  margin-bottom: 15px;
  width: 260px;
}
</style>
</head>

<body>
<h2>Electronic Shelf Labels</h2>

<form action="/" method="get">
<div class="box">
<h3>Shelf 1</h3>
Item: <input name="i1"><br>
Price: <input name="p1"><br>
Stock: <input name="s1"><br>
</div>

<div class="box">
<h3>Shelf 2</h3>
Item: <input name="i2"><br>
Price: <input name="p2"><br>
Stock: <input name="s2"><br>
</div>

<div class="box">
<h3>Shelf 3</h3>
Item: <input name="i3"><br>
Price: <input name="p3"><br>
Stock: <input name="s3"><br>
</div>

<input type="submit" value="Update Shelves">
</form>
</body>
</html>
"""

# ================= WEB SERVER =================
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
s = socket.socket()
s.bind(addr)
s.listen(1)
s.settimeout(0.1)

# ================= MAIN LOOP =================
last_display = time.ticks_ms()

while True:

    # ---- Handle Web Request ----
    try:
        cl, addr = s.accept()
        req = cl.recv(1024).decode()

        try:
            query = req.split("GET /?")[1].split(" HTTP")[0]
        except:
            query = ""

        if query != "":
            items[0]["item"]  = get_value(query, "i1", "EMPTY")
            items[0]["price"] = get_value(query, "p1", "-")
            items[0]["stock"] = get_value(query, "s1", "-")

            items[1]["item"]  = get_value(query, "i2", "EMPTY")
            items[1]["price"] = get_value(query, "p2", "-")
            items[1]["stock"] = get_value(query, "s2", "-")

            items[2]["item"]  = get_value(query, "i3", "EMPTY")
            items[2]["price"] = get_value(query, "p3", "-")
            items[2]["stock"] = get_value(query, "s3", "-")

            # Upload Shelf 1 to cloud
            send_to_thingspeak(
                items[0]["item"],
                items[0]["price"],
                items[0]["stock"]
            )

        cl.send(
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html\r\n"
            "Cache-Control: no-store\r\n\r\n"
        )
        cl.send(html)
        cl.close()

    except:
        pass

    # ---- LCD Rotation ----
    if time.ticks_diff(time.ticks_ms(), last_display) > 2000:
        data = items[current_index]
        line1, line2 = format_style(
            data["item"],
            data["price"],
            data["stock"]
        )

        lcd.clear()
        lcd.putstr(line1)
        lcd.move_to(0, 1)
        lcd.putstr(line2)

        current_index = (current_index + 1) % 3
        last_display = time.ticks_ms()
