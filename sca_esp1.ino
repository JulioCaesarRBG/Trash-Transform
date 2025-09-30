#include <WiFi.h>
#include <SPI.h>
#include <Wire.h>
#include <Adafruit_SSD1306.h>
#include <MFRC522.h>

// Konfigurasi WiFi
const char* ssid = "Nijika Best Girl";
const char* password = "nijikasayang";
const char* serverIP = "192.168.137.1";
const uint16_t serverPort = 5000;

// Pin RFID
#define RST_PIN 22
#define SS_PIN 5

// // Pin I2C OLED
// #define OLED_SDA 4
// #define OLED_SCL 15

// OLED
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_ADDRESS 0x3C
#define OLED_SDA 4
#define OLED_SCL 15
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire);

MFRC522 mfrc522(SS_PIN, RST_PIN); // Inisialisasi RFID
WiFiClient client;

void displayText(const char* text) {
  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 20);
  display.println(text);
  display.display();
}

void setup() {
  Serial.begin(115200);
  SPI.begin();  
  mfrc522.PCD_Init();

  // Inisialisasi I2C pada pin khusus
  Wire.begin(OLED_SDA, OLED_SCL);

  // Inisialisasi OLED
  if (!display.begin(SSD1306_BLACK, OLED_ADDRESS)) {
    Serial.println("OLED tidak ditemukan, cek koneksi!");
    while (true);
  }
  display.clearDisplay();
  displayText("Waiting...");

  // Sambungkan ke WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.println("Menghubungkan ke WiFi...");
  }
  Serial.println("Terhubung ke WiFi");
  delay(1000);
}

void loop() {
  // Periksa apakah ada kartu RFID
  if (!mfrc522.PICC_IsNewCardPresent() || !mfrc522.PICC_ReadCardSerial()) {
    return;
  }

  // Dapatkan UID
  String uid = "";
  for (byte i = 0; i < mfrc522.uid.size; i++) {
    uid += String(mfrc522.uid.uidByte[i], HEX);
  }
  uid.toUpperCase();
  Serial.println("UID: " + uid);

  // Kirim UID ke server Python
  if (client.connect(serverIP, serverPort)) {
    client.println(uid);
    client.stop();
    displayText("Data Send");
  } else {
    Serial.println("Gagal terhubung ke server");
    displayText("Data Send Failed");
  }
  display.display();

  delay(10000); // Tunggu sejenak sebelum membaca lagi
  displayText("Waiting...");
}

