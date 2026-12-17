
import { useEffect, useState } from "react";

import { api } from "../services/api";

import {
  Archive,
  RotateCcw,
  RefreshCw
} from "lucide-react";


function imageSource(value) {
  if (!value) return null;

  if (
    value.startsWith("data:") ||
    value.startsWith("http://") ||
    value.startsWith("https://")
  ) {
    return value;
  }

  return `data:image/png;base64,${value}`;
}


export default function RestoreHistory() {

  const [backups, setBackups] = useState([]);
  const [requests, setRequests] = useState([]);

  const [loading, setLoading] = useState(true);
  const [workingId, setWorkingId] = useState(null);
  const [error, setError] = useState("");


  const loadData = async () => {

    setLoading(true);
    setError("");

    try {

      const [backupResponse, requestResponse] = await Promise.all([
        api.get("/restore/my-backups"),
        api.get("/restore/my-requests")
      ]);

      setBackups(backupResponse.data);
      setRequests(requestResponse.data);

    } catch (err) {

      setError(
        err.response?.data?.detail ||
        "Unable to load archived history."
      );

    } finally {
      setLoading(false);
    }
  };


  useEffect(() => {
    loadData();
  }, []);


  const submitRequest = async (backupId) => {

    const confirmed = window.confirm(
      "Send this history restoration request to the admin?"
    );

    if (!confirmed) return;

    setWorkingId(backupId);

    try {

      await api.post("/restore/request", {
        backup_id: backupId
      });

      alert("Restore request submitted successfully.");

      await loadData();

    } catch (err) {

      alert(
        err.response?.data?.detail ||
        "Unable to submit restore request."
      );

    } finally {
      setWorkingId(null);
    }
  };


  return (

    <div className="max-w-6xl mx-auto space-y-8">

      <div className="flex justify-between items-center gap-3">

        <div>
          <h2 className="text-2xl font-bold text-gray-900">
            Restore History
          </h2>

          <p className="text-gray-500 mt-1">
            Request admin approval to restore archived predictions.
          </p>
        </div>

        <button
          onClick={loadData}
          className="flex items-center gap-2 border rounded-lg px-4 py-2"
        >
          <RefreshCw size={16} />
          Refresh
        </button>

      </div>


      {error && (
        <div className="bg-red-50 text-red-700 p-4 rounded-xl">
          {error}
        </div>
      )}


      <section>

        <h3 className="text-lg font-bold mb-4">
          Archived Predictions
        </h3>


        {loading ? (

          <p className="text-gray-500">Loading...</p>

        ) : backups.length === 0 ? (

          <div className="bg-white border rounded-xl p-8 text-center">
            <Archive className="mx-auto text-gray-400 mb-3" size={32} />
            <p className="text-gray-500">
              No archived predictions found.
            </p>
          </div>

        ) : (

          <div className="grid md:grid-cols-2 gap-5">

            {backups.map((item) => {

              const alreadyRequested = requests.some(
                (request) =>
                  request.backup_id === item.backup_id &&
                  request.request_status === "Pending"
              );

              return (

                <div
                  key={item.backup_id}
                  className="bg-white border rounded-2xl p-5 shadow-sm"
                >

                  {item.image && (
                    <img
                      src={imageSource(item.image)}
                      alt="Archived prediction"
                      className="w-full h-48 object-contain bg-gray-100 rounded-xl mb-4"
                    />
                  )}

                  <div className="space-y-2">

                    <p className="font-semibold">
                      Prediction #{item.original_history_id}
                    </p>

                    <p className="text-sm text-gray-500 capitalize">
                      Mode: {item.prediction_type || "Not available"}
                    </p>

                    <p className="text-sm text-gray-500">
                      Confidence: {item.confidence ?? "—"}%
                    </p>

                    <p className="text-sm text-gray-500">
                      Archived: {item.archived_at
                        ? new Date(item.archived_at).toLocaleString()
                        : "—"}
                    </p>

                    <p className="text-sm">
                      Status: <strong>{item.restore_status}</strong>
                    </p>

                  </div>


                  <button
                    onClick={() => submitRequest(item.backup_id)}
                    disabled={
                      item.restore_status !== "Archived" ||
                      alreadyRequested ||
                      workingId === item.backup_id
                    }
                    className="mt-4 w-full flex items-center justify-center gap-2 bg-green-600 text-white py-3 rounded-xl font-semibold disabled:bg-gray-300 disabled:text-gray-600"
                  >

                    <RotateCcw size={17} />

                    {alreadyRequested
                      ? "Request Pending"
                      : item.restore_status !== "Archived"
                      ? "Already Restored"
                      : workingId === item.backup_id
                      ? "Submitting..."
                      : "Request Restore"}

                  </button>

                </div>

              );
            })}

          </div>

        )}

      </section>


      <section>

        <h3 className="text-lg font-bold mb-4">
          My Restore Requests
        </h3>

        <div className="bg-white border rounded-xl overflow-x-auto">

          <table className="w-full text-left">

            <thead className="bg-gray-50 text-sm text-gray-600">
              <tr>
                <th className="p-4">Request ID</th>
                <th className="p-4">Backup ID</th>
                <th className="p-4">Requested At</th>
                <th className="p-4">Status</th>
                <th className="p-4">Admin Remarks</th>
              </tr>
            </thead>

            <tbody>

              {requests.map((item) => (
                <tr key={item.request_id} className="border-t">

                  <td className="p-4">#{item.request_id}</td>

                  <td className="p-4">#{item.backup_id}</td>

                  <td className="p-4 text-sm">
                    {item.requested_at
                      ? new Date(item.requested_at).toLocaleString()
                      : "—"}
                  </td>

                  <td className="p-4 font-semibold">
                    {item.request_status}
                  </td>

                  <td className="p-4 text-sm">
                    {item.admin_remarks || "—"}
                  </td>

                </tr>
              ))}

              {requests.length === 0 && (
                <tr>
                  <td colSpan="5" className="p-6 text-center text-gray-500">
                    No restore requests submitted.
                  </td>
                </tr>
              )}

            </tbody>

          </table>

        </div>

      </section>

    </div>

  );
}
