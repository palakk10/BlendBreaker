import { useState } from 'react';
import { UploadCloud, CheckCircle2, Save } from 'lucide-react';
import { analyzeImage } from '../services/api'; // Yahan se 'api' hata diya hai
import { useNavigate } from 'react-router-dom';

export default function Detect() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [mode, setMode] = useState("segmentation"); // Default mode
  const navigate = useNavigate();

  const handleUpload = (e) => {
    const f = e.target.files[0];
    if (f) { setFile(f); setPreview(URL.createObjectURL(f)); setResult(null); setSaved(false); }
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    try {
      const data = await analyzeImage(file, mode); 
      setResult({ ...data });
    } catch (err) {
      alert("Error analyzing image: " + err.message);
    }
    setLoading(false);
  };

  const handleSave = async () => {
    if (!result || saved) return;
    setSaving(true);
    try {
      const token = localStorage.getItem("token");
      const res = await fetch("http://localhost:8000/save_detection", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token && { "Authorization": `Bearer ${token}` })
        },
        body: JSON.stringify({
          image_data: result.resultImage, 
          confidence: result.confidence
        })
      });

      if (!res.ok) throw new Error("Failed to save");
      
      setSaved(true);
      alert("Image successfully saved to your Dashboard!");
    } catch (err) {
      alert("Failed to save image. Please try again.");
    }
    setSaving(false);
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-extrabold text-gray-900">Detect Camouflaged Objects</h2>
        <p className="text-gray-500 mt-2">Upload an image to run the YOLOv8 model.</p>
      </div>

      {preview && !result && (
        <div className="flex justify-center gap-4 mb-6">
          <button 
            onClick={() => setMode("segmentation")} 
            className={`px-6 py-2 rounded-lg font-bold ${mode === "segmentation" ? "bg-green-600 text-white" : "bg-gray-200"}`}
          >
            Segmentation
          </button>
          <button 
            onClick={() => setMode("detection")} 
            className={`px-6 py-2 rounded-lg font-bold ${mode === "detection" ? "bg-green-600 text-white" : "bg-gray-200"}`}
          >
            Detection
          </button>
        </div>
      )}

      {!preview ? (
        <div className="bg-white p-12 rounded-2xl shadow-sm border-2 border-dashed border-green-300 text-center">
          <UploadCloud className="w-16 h-16 text-green-500 mx-auto mb-4" />
          <h3 className="text-xl font-bold text-gray-800 mb-2">Upload Image</h3>
          <p className="text-gray-500 mb-6">JPG, JPEG, PNG supported</p>
          <input type="file" onChange={handleUpload} className="hidden" id="fileInput" />
          <label htmlFor="fileInput" className="bg-green-600 text-white px-6 py-3 rounded-xl font-bold cursor-pointer hover:bg-green-700 transition">
            Browse Files
          </label>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="relative bg-black rounded-2xl overflow-hidden flex justify-center">
            <div className="relative">
              <img src={preview} className="max-h-[500px] object-contain" alt="Preview" />
              {result && result.boundingBox && (
                <div className="absolute border-2 border-red-500" style={{
                  left: `${result.boundingBox.x * 100}%`, top: `${result.boundingBox.y * 100}%`,
                  width: `${result.boundingBox.width * 100}%`, height: `${result.boundingBox.height * 100}%`
                }}>
                  <span className="bg-red-500 text-white text-xs px-2 py-1 absolute -top-6">{result.confidence}%</span>
                </div>
              )}
            </div>
          </div>

          {!result ? (
            <button onClick={handleAnalyze} disabled={loading} className="w-full bg-green-700 text-white py-4 rounded-xl font-bold hover:bg-green-800 transition">
              {loading ? "Analyzing..." : `Run AI Analysis (${mode})`}
            </button>
          ) : (
            <div className="flex flex-col gap-4">
              {result.resultImage && (
                 <div className="bg-white p-4 rounded-xl border shadow-sm text-center">
                    <h4 className="font-bold text-gray-700 mb-2">AI Result</h4>
                    <img src={result.resultImage} alt="Result" className="mx-auto max-h-[400px] rounded-lg" />
                 </div>
              )}
              {result.mask && (
                 <div className="bg-white p-4 rounded-xl border shadow-sm text-center">
                    <h4 className="font-bold text-gray-700 mb-2">Mask</h4>
                    <img src={result.mask} alt="Mask" className="mx-auto max-h-[400px] rounded-lg bg-gray-100" />
                 </div>
              )}

              <div className="bg-green-50 p-6 rounded-xl border border-green-200 flex justify-between items-center">
                <div className="flex items-center gap-3 text-green-800">
                  <CheckCircle2 className="w-6 h-6" />
                  <div>
                    <p className="font-bold">{result.status}</p>
                    <p className="text-sm">Confidence: {result.confidence}%</p>
                  </div>
                </div>
                <button onClick={() => navigate('/dashboard')} className="bg-white text-green-700 px-4 py-2 rounded-lg font-bold border border-green-200">Go to Dashboard</button>
              </div>

              <div className="bg-blue-50 p-6 rounded-xl border border-blue-200 flex justify-between items-center">
                <div>
                  <h3 className="font-bold text-blue-900">Do you want to save this image?</h3>
                  <p className="text-sm text-blue-700">Saving will add it to your Dashboard history.</p>
                </div>
                <button 
                  onClick={handleSave} 
                  disabled={saving || saved}
                  className={`px-6 py-3 rounded-xl font-bold flex items-center gap-2 transition ${
                    saved ? 'bg-gray-300 text-gray-600 cursor-not-allowed' : 'bg-blue-600 text-white hover:bg-blue-700'
                  }`}
                >
                  <Save className="w-5 h-5" /> 
                  {saving ? "Saving..." : saved ? "Saved!" : "Save to History"}
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}