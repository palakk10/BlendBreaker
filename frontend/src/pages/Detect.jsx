
import { useState, useEffect } from "react";

import {
  UploadCloud,
  CheckCircle2,
  Save,
  RotateCcw
} from "lucide-react";

import { useNavigate } from "react-router-dom";

import {
  analyzeImage,
  saveDetection
} from "../services/api";


function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();

    reader.onload = () => {
      if (typeof reader.result !== "string") {
        reject(new Error("Unable to read image"));
        return;
      }

      resolve(reader.result);
    };

    reader.onerror = () => {
      reject(new Error("Unable to read original image"));
    };

    reader.readAsDataURL(file);
  });
}


function getImageSource(value) {
  if (!value) return "";

  if (
    value.startsWith("data:") ||
    value.startsWith("http://") ||
    value.startsWith("https://") ||
    value.startsWith("blob:")
  ) {
    return value;
  }

  return `data:image/png;base64,${value}`;
}


export default function Detect() {

  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [originalImageData, setOriginalImageData] = useState(null);

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const [mode, setMode] = useState("segmentation");

  const navigate = useNavigate();


  useEffect(() => {
    return () => {
      if (preview) {
        URL.revokeObjectURL(preview);
      }
    };
  }, [preview]);


  const handleUpload = async (event) => {

    const selectedFile = event.target.files?.[0];

    if (!selectedFile) return;

    const allowedTypes = [
      "image/jpeg",
      "image/jpg",
      "image/png"
    ];

    if (!allowedTypes.includes(selectedFile.type)) {
      alert("Please upload JPG, JPEG or PNG image.");
      event.target.value = "";
      return;
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      alert("Image size must be below 10 MB.");
      event.target.value = "";
      return;
    }

    try {

      const imageData = await fileToBase64(selectedFile);

      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setOriginalImageData(imageData);

      setResult(null);
      setSaved(false);

    } catch (error) {
      alert(error.message);
    }
  };


  const handleAnalyze = async () => {

    if (!file) {
      alert("Please upload an image first.");
      return;
    }

    setLoading(true);

    try {

      const data = await analyzeImage(file, mode);

      setResult(data);
      setSaved(false);

    } catch (error) {

      alert("Error analyzing image: " + error.message);

    } finally {
      setLoading(false);
    }
  };


  const handleSave = async () => {

    if (!result || saved || !originalImageData) return;

    setSaving(true);

    try {

      await saveDetection({
        image_data: result.resultImage,
        confidence: Number(result.confidence),
        prediction_type: mode,
        original_image_data: originalImageData,
        result_image_data: result.resultImage,
        mask_data: result.mask || null,
        bounding_box: result.boundingBox || null,
      });

      setSaved(true);

      alert("Prediction successfully saved to your history!");

    } catch (error) {

      alert(
        error.response?.data?.detail ||
        error.message ||
        "Failed to save prediction."
      );

    } finally {
      setSaving(false);
    }
  };


  const handleReset = () => {

    setFile(null);
    setPreview(null);
    setOriginalImageData(null);
    setResult(null);
    setSaved(false);
    setMode("segmentation");
  };


  return (

    <div className="max-w-5xl mx-auto">

      <div className="text-center mb-8">

        <h2 className="text-3xl font-extrabold text-gray-900">
          Detect Camouflaged Objects
        </h2>

        <p className="text-gray-500 mt-2">
          Upload an image to run the existing YOLOv8 model.
        </p>

      </div>


      {preview && !result && (

        <div className="flex justify-center gap-4 mb-6">

          <button
            onClick={() => setMode("segmentation")}
            className={`px-6 py-2 rounded-lg font-bold ${
              mode === "segmentation"
                ? "bg-green-600 text-white"
                : "bg-gray-200"
            }`}
          >
            Segmentation
          </button>

          <button
            onClick={() => setMode("detection")}
            className={`px-6 py-2 rounded-lg font-bold ${
              mode === "detection"
                ? "bg-green-600 text-white"
                : "bg-gray-200"
            }`}
          >
            Detection
          </button>

        </div>

      )}


      {!preview ? (

        <div className="bg-white p-12 rounded-2xl shadow-sm border-2 border-dashed border-green-300 text-center">

          <UploadCloud className="w-16 h-16 text-green-500 mx-auto mb-4" />

          <h3 className="text-xl font-bold text-gray-800 mb-2">
            Upload Image
          </h3>

          <p className="text-gray-500 mb-6">
            JPG, JPEG, PNG supported (maximum 10 MB)
          </p>

          <input
            type="file"
            accept="image/jpeg,image/png,image/jpg"
            onChange={handleUpload}
            className="hidden"
            id="fileInput"
          />

          <label
            htmlFor="fileInput"
            className="bg-green-600 text-white px-6 py-3 rounded-xl font-bold cursor-pointer hover:bg-green-700 transition"
          >
            Browse Files
          </label>

        </div>

      ) : (

        <div className="space-y-6">


          {/* ORIGINAL IMAGE */}

          <div className="bg-white p-4 rounded-xl border shadow-sm">

            <h4 className="font-bold text-gray-700 mb-3">
              Original Image
            </h4>

            <div className="flex justify-center items-center overflow-hidden rounded-xl bg-white">

              <img
                src={preview}
                alt="Original preview"
                className="block max-w-full max-h-[600px] w-auto h-auto object-contain"
              />

            </div>

          </div>


          {!result ? (

            <button
              onClick={handleAnalyze}
              disabled={loading}
              className="w-full bg-green-700 text-white py-4 rounded-xl font-bold hover:bg-green-800 transition disabled:opacity-60"
            >
              {loading
                ? "Analyzing Image..."
                : `Run AI Analysis (${mode})`}
            </button>

          ) : (

            <div className="flex flex-col gap-4">


              {/* AI RESULT */}

              {result.resultImage && (

                <div className="bg-white p-4 rounded-xl border shadow-sm">

                  <h4 className="font-bold text-gray-700 mb-3">
                    AI Result
                  </h4>

                  <div className="flex justify-center overflow-hidden rounded-xl">

                    <img
                      src={getImageSource(result.resultImage)}
                      alt="AI prediction result"
                      className="block max-w-full max-h-[500px] w-auto h-auto object-contain"
                    />

                  </div>

                </div>

              )}


              {/* SEGMENTATION MASK */}

              {result.mask && (

                <div className="bg-white p-4 rounded-xl border shadow-sm">

                  <h4 className="font-bold text-gray-700 mb-3">
                    Segmentation Mask
                  </h4>

                  <div className="flex justify-center overflow-hidden rounded-xl">

                    <img
                      src={getImageSource(result.mask)}
                      alt="Segmentation mask"
                      className="block max-w-full max-h-[500px] w-auto h-auto object-contain"
                    />

                  </div>

                </div>

              )}


              {/* PREDICTION DETAILS */}

              <div className="bg-green-50 p-6 rounded-xl border border-green-200 flex flex-col sm:flex-row justify-between items-center gap-4">

                <div className="flex items-center gap-3 text-green-800">

                  <CheckCircle2 className="w-6 h-6" />

                  <div>

                    <p className="font-bold">
                      {result.status}
                    </p>

                    <p className="text-sm">
                      Confidence: {result.confidence}%
                    </p>

                    <p className="text-sm capitalize">
                      Mode: {mode}
                    </p>

                  </div>

                </div>

                <button
                  onClick={() => navigate("/dashboard")}
                  className="bg-white text-green-700 px-4 py-2 rounded-lg font-bold border border-green-200"
                >
                  Go to Dashboard
                </button>

              </div>


              {/* SAVE PREDICTION */}

              <div className="bg-blue-50 p-6 rounded-xl border border-blue-200 flex flex-col sm:flex-row justify-between items-center gap-4">

                <div>

                  <h3 className="font-bold text-blue-900">
                    Save this prediction?
                  </h3>

                  <p className="text-sm text-blue-700">
                    Original image, result, mask and prediction details will be saved.
                  </p>

                </div>

                <button
                  onClick={handleSave}
                  disabled={saving || saved}
                  className={`px-6 py-3 rounded-xl font-bold flex items-center gap-2 transition ${
                    saved
                      ? "bg-gray-300 text-gray-600 cursor-not-allowed"
                      : "bg-blue-600 text-white hover:bg-blue-700"
                  }`}
                >

                  <Save className="w-5 h-5" />

                  {saving
                    ? "Saving..."
                    : saved
                    ? "Saved!"
                    : "Save to History"}

                </button>

              </div>

            </div>

          )}


          <button
            onClick={handleReset}
            className="w-full flex justify-center items-center gap-2 border border-gray-300 bg-white py-3 rounded-xl font-semibold text-gray-700 hover:bg-gray-50"
          >
            <RotateCcw size={18} />
            Upload Another Image
          </button>

        </div>

      )}

    </div>

  );
}
