
import axios from "axios";

const API_BASE_URL = "http://localhost:8000";

// Shared API client — Login.jsx aur AuthContext.jsx bhi ise use karenge.
export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    Accept: "application/json",
  },
});

// Har request ke saath saved authentication token bhejo.
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// Image upload aur detection/segmentation prediction.
export const analyzeImage = async (file, mode = "segmentation") => {
  try {
    const formData = new FormData();

    formData.append("file", file);
    formData.append("mode", mode);

    const response = await api.post("/predict", formData);

    const data = response.data;

    return {
      status: data.status,
      confidence: data.confidence,
      boundingBox: data.boundingBox,
      mask: data.maskBase64,
      resultImage: data.saved_image_data,
      processingTime: data.processingTime ?? "1.2 seconds",
      object: data.object ?? "Camouflaged Object",
    };
  } catch (error) {
    console.error("API Error:", error);

    throw new Error(
      error.response?.data?.detail ||
      error.message ||
      "Image analysis failed"
    );
  }
};
