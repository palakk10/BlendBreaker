
import { useEffect, useState } from "react";

import {
  Trash2,
  Eye,
  X,
  RefreshCw
} from "lucide-react";

import {
  getHistory,
  getHistoryItem,
  deleteHistory
} from "../services/api";


function getImageSource(value, type = "image/png") {

  if (!value) return null;

  if (
    value.startsWith("data:") ||
    value.startsWith("http://") ||
    value.startsWith("https://") ||
    value.startsWith("/")
  ) {
    return value;
  }

  return `data:${type};base64,${value}`;
}


export default function History() {

  const [history, setHistory] = useState([]);

  const [selected, setSelected] = useState(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const [deletingId, setDeletingId] = useState(null);


  const fetchHistory = async () => {

    try {

      setLoading(true);
      setError("");

      const data = await getHistory();

      setHistory(data);

    } catch (err) {

      setError(
        err.response?.data?.detail ||
        "Unable to load history"
      );

    } finally {
      setLoading(false);
    }
  };


  useEffect(() => {
    fetchHistory();
  }, []);


  const handleView = async (id) => {

    try {

      const data = await getHistoryItem(id);

      setSelected(data);

    } catch (err) {

      alert(
        err.response?.data?.detail ||
        "Unable to load prediction"
      );

    }
  };


  const handleDelete = async (id) => {

    const confirmed = window.confirm(
      "Delete this history record? It will be archived."
    );

    if (!confirmed) return;

    try {

      setDeletingId(id);

      await deleteHistory(id);

      setHistory((previous) =>
        previous.filter((item) => item.id !== id)
      );

    } catch (err) {

      alert(
        err.response?.data?.detail ||
        "Unable to delete history"
      );

    } finally {
      setDeletingId(null);
    }
  };


  if (loading) {
    return (
      <div className="text-center py-20">
        Loading history...
      </div>
    );
  }


  return (

    <div className="max-w-6xl mx-auto">

      <div className="flex justify-between items-center mb-6">

        <div>
          <h2 className="text-2xl font-bold text-gray-800">
            Detection History
          </h2>

          <p className="text-gray-500 text-sm mt-1">
            View your previously saved predictions.
          </p>
        </div>

        <button
          onClick={fetchHistory}
          className="flex items-center gap-2 px-4 py-2 border rounded-lg hover:bg-gray-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>

      </div>


      {error && (
        <div className="bg-red-50 text-red-600 p-4 rounded-xl mb-5">
          {error}
        </div>
      )}


      {history.length === 0 ? (

        <div className="bg-white p-12 rounded-2xl text-center border">

          <h3 className="text-lg font-semibold text-gray-700">
            No saved predictions yet
          </h3>

          <p className="text-gray-500 text-sm mt-2">
            Your saved detection and segmentation results will appear here.
          </p>

        </div>

      ) : (

        <div className="bg-white rounded-2xl shadow-sm border overflow-x-auto">

          <table className="w-full text-left border-collapse">

            <thead>
              <tr className="bg-gray-50 border-b text-gray-600 text-sm">

                <th className="p-4">Image</th>
                <th className="p-4">Mode</th>
                <th className="p-4">Confidence</th>
                <th className="p-4">Date</th>
                <th className="p-4">Actions</th>

              </tr>
            </thead>


            <tbody>

              {history.map((item) => (

                <tr
                  key={item.id}
                  className="border-b hover:bg-gray-50"
                >

                  <td className="p-4">

                    <img
                      src={getImageSource(item.image)}
                      alt="Prediction"
                      className="w-20 h-14 object-cover rounded-lg"
                    />

                  </td>


                  <td className="p-4 capitalize text-gray-600">
                    {item.prediction_type || "Not available"}
                  </td>


                  <td className="p-4 font-bold text-green-700">
                    {Number(item.confidence).toFixed(2)}%
                  </td>


                  <td className="p-4 text-gray-500 text-sm">
                    {item.date
                      ? new Date(item.date).toLocaleString()
                      : "Not available"}
                  </td>


                  <td className="p-4">

                    <div className="flex gap-2">

                      <button
                        onClick={() => handleView(item.id)}
                        title="View result"
                        className="p-2 rounded-lg text-blue-600 hover:bg-blue-50"
                      >
                        <Eye size={18} />
                      </button>


                      <button
                        onClick={() => handleDelete(item.id)}
                        disabled={deletingId === item.id}
                        title="Archive history"
                        className="p-2 rounded-lg text-red-500 hover:bg-red-50 disabled:opacity-50"
                      >
                        <Trash2 size={18} />
                      </button>

                    </div>

                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      )}


      {/* Prediction details modal */}

      {selected && (

        <div className="fixed inset-0 bg-black/60 z-[100] flex items-center justify-center p-4">

          <div className="bg-white rounded-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">

            <div className="flex justify-between items-center p-5 border-b">

              <h3 className="text-xl font-bold">
                Saved Prediction Result
              </h3>

              <button
                onClick={() => setSelected(null)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <X />
              </button>

            </div>


            <div className="p-5 space-y-5">

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

                <div>
                  <p className="font-semibold mb-2">
                    Original Image
                  </p>

                  {selected.original_image_data ? (

                    <img
                      src={getImageSource(selected.original_image_data)}
                      alt="Original"
                      className="w-full rounded-xl border"
                    />

                  ) : (
                    <p className="text-gray-500 text-sm">
                      Original image was not saved for this prediction.
                    </p>
                  )}

                </div>


                <div>
                  <p className="font-semibold mb-2">
                    Processed Result
                  </p>

                  <img
                    src={getImageSource(
                      selected.result_image_data || selected.image
                    )}
                    alt="Processed result"
                    className="w-full rounded-xl border"
                  />

                </div>

              </div>


              {selected.mask_data && (

                <div>

                  <p className="font-semibold mb-2">
                    Segmentation Mask
                  </p>

                  <img
                    src={getImageSource(selected.mask_data)}
                    alt="Segmentation mask"
                    className="max-h-80 rounded-xl border"
                  />

                </div>

              )}


              <div className="grid grid-cols-2 gap-4 bg-gray-50 p-4 rounded-xl">

                <div>
                  <p className="text-gray-500 text-sm">
                    Confidence
                  </p>

                  <p className="font-bold text-green-700">
                    {selected.confidence}%
                  </p>
                </div>


                <div>
                  <p className="text-gray-500 text-sm">
                    Prediction Mode
                  </p>

                  <p className="font-semibold capitalize">
                    {selected.prediction_type || "Not available"}
                  </p>
                </div>

              </div>


              {selected.bounding_box && (

                <div>

                  <p className="font-semibold mb-2">
                    Bounding Box Data
                  </p>

                  <pre className="bg-gray-900 text-green-300 p-4 rounded-xl text-sm overflow-x-auto">
                    {JSON.stringify(selected.bounding_box, null, 2)}
                  </pre>

                </div>

              )}

            </div>

          </div>

        </div>

      )}

    </div>

  );
}
