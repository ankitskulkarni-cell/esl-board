# ESL Board 🏪

An Electronic Shelf Label system built on ESP32 using MicroPython. Update item name, price and stock on a 16x2 LCD display wirelessly via a web interface, and sync data to the ThingSpeak cloud.

![MicroPython](https://img.shields.io/badge/MicroPython-ESP32-blue?style=for-the-badge)
![IoT](https://img.shields.io/badge/IoT-ThingSpeak-green?style=for-the-badge)

---

## 📸 Project Photo

![ESL Board](esl-board.jpeg)

---

## ✨ Features

- ESP32 acts as both WiFi client and Access Point
- 16x2 LCD displays item name, price and stock
- Web interface to update 3 shelf labels wirelessly
- Rotates through shelf data every 2 seconds on LCD
- Syncs shelf data to ThingSpeak cloud

## 🛠️ Hardware Required

- ESP32
- 16x2 I2C LCD Display (address 0x27 or 0x3F)
- Power supply / USB cable

## 🚀 Getting Started

1. Flash MicroPython on your ESP32
2. Install `lcd_api.py` and `i2c_lcd.py` libraries on the board
3. Edit `esl_board.py`:
   - Add your WiFi credentials: `WIFI_SSID` and `WIFI_PASS`
   - Add your ThingSpeak API key: `YOUR_API_KEY`
4. Upload `esl_board.py` to ESP32 and run it
5. Connect to `ESL-BOARD` WiFi and open `192.168.4.1` in browser

## 📡 ThingSpeak Setup

1. Create a free account at [thingspeak.com](https://thingspeak.com)
2. Create a new channel with 3 fields (Item, Price, Stock)
3. Copy your Write API Key and paste it in the code

## 🛠️ Tech Stack

- MicroPython
- ESP32
- I2C LCD (16x2)
- ThingSpeak Cloud API

## 📄 License

MIT — free to use and modify.

---

> Made by [@ankitskulkarni-cell](https://github.com/ankitskulkarni-cell)
