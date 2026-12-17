
import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

import {
  Trash2,
  Calendar,
  Percent,
  Image as ImageIcon,
  ScanSearch
} from "lucide-react";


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


export default function UserDashboard() {

  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  const { user } = useAuth();


  const fetchHistory = async () => {

    try {

      const res = await api.get("/history");

      setHistory(res.data);

    } catch (err) {

      console.error("Unable to fetch history:", err);

    } finally {

      setLoading(false);

    }
  };


  useEffect(() => {
    fetchHistory();
  }, []);


  const handleDelete = async (id) => {

    if (!window.confirm("Delete this detection?")) return;

    try {

      await api.delete(`/history/${id}`);

      setHistory((previousHistory) =>
        previousHistory.filter((item) => item.id !== id)
      );

    } catch (err) {

      alert(
        err.response?.data?.detail ||
        "Unable to delete this detection."
      );

    }
  };


  return (

    <div className="max-w-6xl mx-auto space-y-8">


      {/* WELCOME SECTION */}

      <div className="bg-gradient-to-r from-green-700 to-emerald-900 rounded-2xl p-8 text-white flex flex-col sm:flex-row justify-between items-center gap-5 shadow-lg">

        <div>

          <h1 className="text-3xl font-bold mb-1">
            Welcome, {user?.name || "User"}!
          </h1>

          <p className="text-green-100">
            Here is your AI detection history.
          </p>

        </div>

        <Link
          to="/detect"
          className="bg-white text-green-800 px-5 py-2.5 rounded-xl font-bold flex items-center gap-2 hover:bg-gray-100 transition"
        >
          <ScanSearch className="w-5 h-5" />
          New Detection
        </Link>

      </div>


      {/* PAST DETECTIONS */}

      <div>

        <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">

          <ImageIcon className="w-5 h-5 text-gray-500" />

          Past Detections ({history.length})

        </h2>


        {loading ? (

          <div className="bg-white p-12 rounded-2xl text-center border">
            <p className="text-gray-500">
              Loading your detection history...
            </p>
          </div>

        ) : history.length === 0 ? (

          <div className="bg-white p-12 rounded-2xl text-center border border-gray-100">

            <p className="text-gray-500 mb-4">
              You haven't detected anything yet.
            </p>

            <Link
              to="/detect"
              className="text-green-600 font-bold hover:underline"
            >
              Start Analyzing
            </Link>

          </div>

        ) : (

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 items-start">

            {history.map((item) => (

              <div
                key={item.id}
                className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden"
              >

                {/* IMAGE */}

                <div className="relative bg-white flex justify-center items-center p-2">

                  <img
                    src={getImageSource(item.image)}
                    alt="Past detection"
                    className="block w-full h-auto max-h-[380px] object-contain rounded-lg"
                    loading="lazy"
                  />

                  <button
                    onClick={() => handleDelete(item.id)}
                    className="absolute top-3 right-3 bg-red-500 p-2 rounded-lg text-white hover:bg-red-600 transition shadow"
                    title="Delete detection"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>

                </div>


                {/* IMAGE DETAILS */}

                <div className="p-3 flex justify-between items-center gap-2 text-sm font-semibold text-gray-700 border-t">

                  <span className="flex items-center gap-1">

                    <Percent className="w-4 h-4 text-green-600" />

                    {item.confidence}%

                  </span>


                  <span className="flex items-center gap-1 text-gray-400">

                    <Calendar className="w-4 h-4" />

                    {item.date
                      ? new Date(item.date).toLocaleDateString()
                      : "—"}

                  </span>

                </div>

              </div>

            ))}

          </div>

        )}

      </div>

    </div>

  );
}
