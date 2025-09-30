from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from ultralytics import YOLO
from PIL import Image
import io
import os
import sys
from fastapi.middleware.cors import CORSMiddleware

# Inisialisasi aplikasi FastAPI
app = FastAPI()

# Tambahkan middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Ganti "*" dengan daftar domain tertentu jika perlu
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load YOLO model
try:
    model_path = os.getenv('YOLO_MODEL_PATH', 'best.pt')
    model = YOLO(model_path)
    print(f"Model YOLO berhasil dimuat dari {model_path}")
except Exception as e:
    print(f"Error saat memuat model YOLO: {e}")
    sys.exit(1)

@app.post("/detect/")
async def detect(file: UploadFile = File(...)):
    try:
        # Validasi file gambar
        if file.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
            raise HTTPException(
                status_code=400, 
                detail="Invalid file type. Please upload a JPEG or PNG image."
            )

        # Validasi ukuran file (maksimal 10MB)
        file_size = 0
        content = await file.read()
        file_size = len(content)
        
        if file_size > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(
                status_code=400,
                detail="File too large. Maximum size is 10MB."
            )

        # Baca file gambar
        try:
            image = Image.open(io.BytesIO(content))
            # Validasi bahwa file benar-benar gambar
            image.verify()
            # Re-open karena verify() menutup file
            image = Image.open(io.BytesIO(content))
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid image file: {str(e)}"
            )

        # Lakukan deteksi dengan YOLO
        try:
            results = model(image)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error during object detection: {str(e)}"
            )

        # Ambil informasi deteksi
        detections = []
        try:
            if results and len(results) > 0 and results[0].boxes is not None:
                for r in results[0].boxes:
                    detections.append({
                        "class": model.names[int(r.cls)],
                        "confidence": float(r.conf),
                        "bbox": [float(x) for x in r.xyxy[0].tolist()]
                    })
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error processing detection results: {str(e)}"
            )

        return {"detections": detections, "total_objects": len(detections)}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )
