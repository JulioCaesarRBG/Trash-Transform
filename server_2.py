import socket
import time
import cv2
from ultralytics import YOLO
import random
import firebase_admin
from firebase_admin import credentials, firestore
import os
import sys

# Konfigurasi Firebase
try:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Firebase berhasil diinisialisasi")
except Exception as e:
    print(f"Error saat inisialisasi Firebase: {e}")
    sys.exit(1)

# Konfigurasi server
host = os.getenv('SERVER_HOST', '0.0.0.0')
port = int(os.getenv('SERVER_PORT', '5000'))

# Load model YOLO
try:
    model = YOLO("best.pt")
    print("Model YOLO berhasil dimuat")
except Exception as e:
    print(f"Error saat memuat model YOLO: {e}")
    sys.exit(1)

# Membuat socket server
try:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"Server berhasil berjalan di {host}:{port}")
    print("Menunggu koneksi...")
except Exception as e:
    print(f"Error saat membuat socket server: {e}")
    sys.exit(1)

def detect_with_yolo():
    """
    Fungsi untuk menjalankan deteksi objek dengan YOLO menggunakan webcam.
    Berhenti setelah 15 detik atau jika objek terdeteksi.
    """
    print("Menjalankan YOLO dengan webcam...")
    try:
        cap = cv2.VideoCapture(1)
        if not cap.isOpened():
            print("Error: Tidak dapat membuka webcam")
            return None
    except Exception as e:
        print(f"Error saat mengakses webcam: {e}")
        return None
    
    start_time = time.time()
    detected_classes = []

    conf_threshold = 0.8

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Tidak dapat membaca frame dari webcam.")
            break

        try:
            # Deteksi objek menggunakan YOLOv8
            results = model(frame, conf=conf_threshold)
            annotated_frame = results[0].plot()

            for result in results:
                if result.boxes:
                    for box in result.boxes:
                        if box.conf >= conf_threshold:
                            class_id = int(box.cls)
                            class_name = model.names[class_id]
                            detected_classes.append(class_name)

            cv2.imshow("YOLOv8 Detection", annotated_frame)
        except Exception as e:
            print(f"Error saat melakukan deteksi YOLO: {e}")
            continue

        if detected_classes or time.time() - start_time > 15:
            if detected_classes:
                print(f"Objek terdeteksi: {set(detected_classes)}")
            else:
                print("Tidak ada objek terdeteksi dalam 15 detik.")
            break

        try:
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Deteksi dihentikan oleh pengguna.")
                break
        except Exception as e:
            print(f"Error pada cv2.waitKey: {e}")
            break

    try:
        cap.release()
        cv2.destroyAllWindows()
    except Exception as e:
        print(f"Error saat menutup webcam: {e}")

    return detected_classes[0] if detected_classes else None

def send_point_to_firebase(uid, points):
    """
    Menyimpan poin ke Firebase, menambahkan field 'history_id' berdasarkan document_id yang baru dibuat,
    dan memperbarui field 'total_point' di koleksi 'users'.
    """
    try:
        print(f"Mencari UID di Firebase berdasarkan RFID: {uid}")

        users_ref = db.collection('users')
        query = users_ref.where('RFID', '==', uid).stream()

        user_doc = None
        for doc in query:
            user_doc = doc
            break

        if user_doc:
            user_id = user_doc.id
            user_data = user_doc.to_dict()
            current_total_points = user_data.get('total_point', 0)
            timestamp = firestore.SERVER_TIMESTAMP

            user_ref = db.collection('users').document(user_id)

            # Simpan poin ke koleksi point_history
            point_data = {
                "jumlah_point": points,
                "keterangan": "Poin didapatkan",
                "tanggal_waktu": timestamp,
                "user_id": user_ref
            }

            result = db.collection('point_history').add(point_data)
            doc_ref = result[1]

            print(f"Poin {points} disimpan untuk UID: {uid}, User ID: {user_id}")

            # Tambahkan field history_id di dokumen point_history
            history_id = f"HST-{doc_ref.id}"
            doc_ref.update({
                "history_id": history_id
            })

            print(f"Field 'history_id' ditambahkan: {history_id}")

            # Perbarui total_point di dokumen pengguna
            new_total_points = current_total_points + points
            user_ref.update({"total_point": new_total_points})

            print(f"Total poin diperbarui: {current_total_points} + {points} = {new_total_points}")
        else:
            print(f"UID {uid} tidak ditemukan di Firebase.")
    except Exception as e:
        print(f"Error saat menyimpan poin ke Firebase: {e}")


# Konfigurasi ESP kedua
esp_host = os.getenv('ESP_HOST', '192.168.137.157')
esp_port = int(os.getenv('ESP_PORT', '5001'))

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

try:
    while True:
        print("Menunggu UID RFID...")
        try:
            client_socket, addr = server_socket.accept()
            print(f"Koneksi diterima dari {addr}")

            try:
                data = client_socket.recv(1024).decode('utf-8')
                if data:
                    uid = data.strip()
                    print(f"UID diterima: {uid}")
                    detected_object = detect_with_yolo()

                    # Kirim data hanya jika objek terdeteksi
                    if detected_object:
                        print(f"UID: {uid}, Objek Terdeteksi: {detected_object}")
                        send_to_esp(uid, detected_object)

                        # Kirim poin ke Firebase
                        random_points = random.randint(100, 1000)
                        send_point_to_firebase(uid, random_points)
                    else:
                        print(f"UID: {uid}, Tidak ada objek terdeteksi.")
                else:
                    print("Data kosong diterima")
            except Exception as e:
                print(f"Error saat memproses data dari client: {e}")
            finally:
                client_socket.close()
        except Exception as e:
            print(f"Error saat menerima koneksi: {e}")
            time.sleep(1)  # Wait before retrying
except KeyboardInterrupt:
    print("\nServer dihentikan oleh pengguna")
except Exception as e:
    print(f"Error tidak terduga: {e}")
finally:
    if 'server_socket' in locals():
        server_socket.close()
    print("Server socket ditutup")
