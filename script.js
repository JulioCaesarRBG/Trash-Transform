async function sendImageToAPI(imageFile) {
  // Gunakan environment variable atau default ke localhost
  const apiURL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' 
    ? "http://localhost:8000/detect/" 
    : `http://${window.location.hostname}:8000/detect/`;

  // Buat FormData untuk mengirim file
  const formData = new FormData();
  formData.append("file", imageFile);

  try {
    // Validasi file terlebih dahulu
    if (!imageFile) {
      throw new Error("File gambar tidak valid");
    }

    if (!imageFile.type.match(/^image\/(jpeg|jpg|png)$/)) {
      throw new Error("Tipe file tidak didukung. Gunakan JPEG atau PNG.");
    }

    if (imageFile.size > 10 * 1024 * 1024) { // 10MB limit
      throw new Error("File terlalu besar. Maksimal 10MB.");
    }

    // Kirim gambar ke API
    const response = await fetch(apiURL, {
      method: "POST",
      body: formData,
    });

    // Periksa apakah permintaan berhasil
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(`HTTP error! Status: ${response.status} - ${errorData.error || response.statusText}`);
    }

    // Parsing respons JSON
    const result = await response.json();
    console.log("Detection Results:", result);
    
    // Tampilkan hasil ke user
    displayResults(result);
    return result;
  } catch (error) {
    console.error("Error uploading image:", error);
    displayError(error.message);
    throw error; // Re-throw untuk handling di level atas jika diperlukan
  }
}

// Fungsi untuk menampilkan hasil deteksi
function displayResults(result) {
  // Hapus hasil sebelumnya
  const existingResults = document.getElementById('detection-results');
  if (existingResults) {
    existingResults.remove();
  }

  const resultsDiv = document.createElement('div');
  resultsDiv.id = 'detection-results';
  resultsDiv.innerHTML = '<h3>Hasil Deteksi:</h3>';

  if (result.detections && result.detections.length > 0) {
    const list = document.createElement('ul');
    result.detections.forEach(detection => {
      const listItem = document.createElement('li');
      listItem.textContent = `${detection.class} (Confidence: ${(detection.confidence * 100).toFixed(2)}%)`;
      list.appendChild(listItem);
    });
    resultsDiv.appendChild(list);
  } else {
    resultsDiv.innerHTML += '<p>Tidak ada objek terdeteksi.</p>';
  }

  document.body.appendChild(resultsDiv);
}

// Fungsi untuk menampilkan error
function displayError(message) {
  // Hapus error sebelumnya
  const existingError = document.getElementById('error-message');
  if (existingError) {
    existingError.remove();
  }

  const errorDiv = document.createElement('div');
  errorDiv.id = 'error-message';
  errorDiv.style.color = 'red';
  errorDiv.style.padding = '10px';
  errorDiv.style.border = '1px solid red';
  errorDiv.style.backgroundColor = '#ffe6e6';
  errorDiv.style.marginTop = '10px';
  errorDiv.innerHTML = `<strong>Error:</strong> ${message}`;

  document.body.appendChild(errorDiv);
}

document.getElementById("imageUpload").addEventListener("change", async (event) => {
  const imageFile = event.target.files[0];
  if (imageFile) {
    try {
      await sendImageToAPI(imageFile);
    } catch (error) {
      console.error("Gagal mengirim gambar:", error);
    }
  } else {
    console.error("No file selected!");
    displayError("Tidak ada file yang dipilih!");
  }
});
