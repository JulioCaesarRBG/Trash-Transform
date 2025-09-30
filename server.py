import socket
import time
import cv2
from ultralytics import YOLO

# Konfigurasi server
host = '0.0.0.0'  # Menerima koneksi dari semua alamat IP
port = 5000

# Load custom model YOLOv8
model = YOLO("best.pt")  # Ganti dengan path model custom Anda

# Membuat socket server
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((host, port))
server_socket.listen(5)

print("Menunggu koneksi...")

def detect_with_yolo():
    """
    Fungsi untuk menjalankan deteksi objek dengan YOLOv8 menggunakan webcam.
    Berhenti setelah 15 detik atau jika objek terdeteksi.
    """
    print("Menjalankan YOLOv8 dengan webcam...")
    cap = cv2.VideoCapture(0)  # 0 adalah default webcam
    start_time = time.time()
    detected_classes = []  # List untuk menyimpan nama kelas objek yang terdeteksi

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Tidak dapat membaca frame dari webcam.")
            break

        # Deteksi objek menggunakan YOLOv8
        results = model(frame)
        annotated_frame = results[0].plot()  # Menambahkan bounding box ke frame

        # Cek apakah ada objek yang terdeteksi
        for result in results:
            if result.boxes:  # Jika ada bounding box
                for box in result.boxes:
                    class_id = int(box.cls)  # Ambil ID kelas sebagai integer
                    class_name = model.names[class_id]  # Ambil nama kelas
                    detected_classes.append(class_name)

        # Tampilkan frame dengan anotasi
        cv2.imshow("YOLOv8 Detection", annotated_frame)

        # Keluar jika waktu sudah lebih dari 15 detik atau ada objek yang terdeteksi
        if detected_classes or time.time() - start_time > 15:
            if detected_classes:
                print(f"Objek terdeteksi: {set(detected_classes)}")
            else:
                print("Tidak ada objek terdeteksi dalam 15 detik.")
            break

        # Keluar jika tombol 'q' ditekan
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Deteksi dihentikan oleh pengguna.")
            break

    cap.release()
    cv2.destroyAllWindows()

    # Mengirimkan hanya satu kelas pertama yang terdeteksi
    return detected_classes[0] if detected_classes else None

# Konfigurasi ESP kedua
esp_host = '192.168.137.108'  # Ganti dengan IP ESP kedua
esp_port = 5001

def send_to_esp(uid, detected_object):
    """
    Mengirimkan UID dan kelas objek yang terdeteksi ke ESP kedua dengan delimiter akhir data.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as esp_socket:
            esp_socket.connect((esp_host, esp_port))
            data_to_send = f"UID: {uid}, Objek Terdeteksi: {detected_object}\n"
            esp_socket.sendall(data_to_send.encode('utf-8'))
            print(f"Data dikirim ke ESP: {data_to_send.strip()}")
    except Exception as e:
        print(f"Error saat mengirim data ke ESP: {e}")

while True:
    print("Menunggu UID RFID...")
    client_socket, addr = server_socket.accept()
    print(f"Koneksi diterima dari {addr}")

    data = client_socket.recv(1024).decode('utf-8')
    if data:
        uid = data.strip()
        print(f"UID diterima: {uid}")
        detected_object = detect_with_yolo()

        # Kirim data hanya jika objek terdeteksi
        if detected_object:
            print(f"UID: {uid}, Objek Terdeteksi: {detected_object}")
            send_to_esp(uid, detected_object)
        else:
            print(f"UID: {uid}, Tidak ada objek terdeteksi.")

    client_socket.close()
