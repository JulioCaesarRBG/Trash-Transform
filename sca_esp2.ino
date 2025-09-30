#include <WiFi.h>
#include <ESP32Servo.h>

// Konfigurasi WiFi
const char* ssid = "Nijika Best Girl";
const char* password = "nijikasayang";

// Konfigurasi server
WiFiServer server(5001);

// Pin Servo
const int servo1Pin = 25; // Servo untuk organik
const int servo2Pin = 26; // Servo untuk anorganik
const int servo3Pin = 27; // Servo untuk B3

// Objek Servo
Servo servo1;
Servo servo2;
Servo servo3;

void setup() {
  Serial.begin(115200);

  // Inisialisasi Servo
  servo1.attach(servo1Pin);
  servo2.attach(servo2Pin);
  servo3.attach(servo3Pin);

  // Servo ke posisi awal
  servo1.write(0);
  servo2.write(0);
  servo3.write(0);

  // Inisialisasi WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi terhubung");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  server.begin();
}

void loop() {
  WiFiClient client = server.available();
  if (client) {
    Serial.println("Koneksi diterima");
    String receivedData = "";

    while (client.connected()) {
      while (client.available()) {
        char c = client.read();
        if (c == '\n') { // Akhir data ditemukan
          Serial.print("Data diterima: ");
          Serial.println(receivedData);
          handleData(receivedData);
          receivedData = ""; // Reset untuk menerima data baru
        } else {
          receivedData += c;
        }
      }
    }
    client.stop();
    Serial.println("Koneksi ditutup");
  }
}

// Fungsi untuk menggerakkan servo berdasarkan data yang diterima
void handleData(String data) {
  // Memisahkan data UID dan Objek Terdeteksi
  int index = data.indexOf("Objek Terdeteksi: ");
  if (index >= 0) {
    String objectClass = data.substring(index + 18); // Ambil setelah "Objek Terdeteksi: "
    objectClass.trim(); // Hapus spasi di awal/akhir

    // Konversi ke huruf kecil untuk memastikan pencocokan
    objectClass.toLowerCase();

    if (objectClass == "organik") {
      moveServo(servo1);
    } else if (objectClass == "anorganik") {
      moveServo(servo2);
    } else if (objectClass == "b3") {
      moveServo(servo3);
    } else {
      Serial.println("Kelas objek tidak dikenali.");
    }
  } else {
    Serial.println("Format data tidak valid.");
  }
}

// Fungsi untuk menggerakkan servo
void moveServo(Servo& servo) {
  servo.write(90);
  delay(7000);    
  servo.write(0);
}
