
import { useEffect, useState } from "react";

import {
  LayoutDashboard,
  Users,
  History,
  Archive,
  ClipboardCheck,
  Activity,
  RefreshCw,
  Check,
  X,
  UserCheck,
  UserX,
} from "lucide-react";

import { api } from "../services/api";


const tabs = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "users", label: "Users", icon: Users },
  { id: "history", label: "All History", icon: History },
  { id: "backups", label: "Backups", icon: Archive },
  { id: "requests", label: "Restore Requests", icon: ClipboardCheck },
  { id: "activity", label: "Activity Logs", icon: Activity },
];


function formatDate(value) {
  return value ? new Date(value).toLocaleString() : "—";
}


function ImagePreview({ value }) {
  if (!value) {
    return <span className="text-gray-400 text-sm">No image</span>;
  }

  const source =
    value.startsWith("data:") ||
    value.startsWith("http://") ||
    value.startsWith("https://")
      ? value
      : `data:image/png;base64,${value}`;

  return (
    <img
      src={source}
      alt="Prediction"
      className="w-20 h-16 object-cover rounded-lg border"
    />
  );
}


function StatCard({ title, value, icon: Icon }) {
  return (
    <div className="bg-white border rounded-2xl p-5 shadow-sm">
      <div className="flex justify-between items-center">
        <p className="text-gray-500 text-sm">{title}</p>
        <Icon className="text-green-600" size={22} />
      </div>

      <p className="text-3xl font-extrabold mt-3 text-gray-900">
        {value ?? 0}
      </p>
    </div>
  );
}


export default function AdminPanel() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [data, setData] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [workingId, setWorkingId] = useState(null);


  const loadData = async () => {
    setLoading(true);
    setError("");

    try {
      if (activeTab === "dashboard") {
        const response = await api.get("/admin/dashboard");
        setStats(response.data);
        setData([]);
      }

      if (activeTab === "users") {
        const response = await api.get("/admin/users");
        setData(response.data);
      }

      if (activeTab === "history") {
        const response = await api.get("/admin/history");
        setData(response.data);
      }

      if (activeTab === "backups") {
        const [historyResponse, userResponse] = await Promise.all([
          api.get("/admin/history/archived"),
          api.get("/admin/users/archived"),
        ]);

        setData([
          ...historyResponse.data.map((item) => ({
            ...item,
            backup_type: "History",
          })),
          ...userResponse.data.map((item) => ({
            ...item,
            backup_type: "User",
          })),
        ]);
      }

      if (activeTab === "requests") {
        const response = await api.get("/restore/admin/requests");
        setData(response.data);
      }

      if (activeTab === "activity") {
        const response = await api.get("/admin/activity");
        setData(response.data);
      }

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load admin information."
      );
    } finally {
      setLoading(false);
    }
  };


  useEffect(() => {
    loadData();
  }, [activeTab]);


  const handleUserAction = async (user) => {
    const action = user.is_deleted ? "activate" : "deactivate";

    const confirmed = window.confirm(
      `${action === "activate" ? "Activate" : "Deactivate"} ${user.name}?`
    );

    if (!confirmed) return;

    setWorkingId(user.id);

    try {
      await api.post(`/admin/users/${user.id}/${action}`);
      await loadData();
    } catch (err) {
      alert(
        err.response?.data?.detail ||
        "Unable to update user."
      );
    } finally {
      setWorkingId(null);
    }
  };


  const handleRestoreReview = async (requestId, action) => {
    const remarks = window.prompt(
      `Optional remarks for ${action}:`
    );

    if (remarks === null) return;

    setWorkingId(requestId);

    try {
      await api.patch(`/restore/admin/requests/${requestId}`, {
        action,
        admin_remarks: remarks,
      });

      await loadData();

      alert(`Request ${action}d successfully.`);
    } catch (err) {
      alert(
        err.response?.data?.detail ||
        "Unable to review request."
      );
    } finally {
      setWorkingId(null);
    }
  };


  return (
    <div className="max-w-7xl mx-auto space-y-6">

      <div className="flex flex-col sm:flex-row justify-between gap-3">
        <div>
          <h1 className="text-3xl font-extrabold text-gray-900">
            Admin Panel
          </h1>
          <p className="text-gray-500 mt-1">
            Manage BlendBreaker users, predictions and restore requests.
          </p>
        </div>

        <button
          onClick={loadData}
          disabled={loading}
          className="flex items-center justify-center gap-2 px-4 py-2 rounded-lg border bg-white hover:bg-gray-50"
        >
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>


      <div className="flex gap-2 overflow-x-auto pb-2">
        {tabs.map((tab) => {
          const Icon = tab.icon;

          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 whitespace-nowrap px-4 py-3 rounded-xl font-semibold text-sm ${
                activeTab === tab.id
                  ? "bg-green-600 text-white"
                  : "bg-white border text-gray-600 hover:bg-gray-50"
              }`}
            >
              <Icon size={17} />
              {tab.label}
            </button>
          );
        })}
      </div>


      {error && (
        <div className="bg-red-50 text-red-700 p-4 rounded-xl">
          {error}
        </div>
      )}


      {loading ? (
        <div className="text-center py-16 text-gray-500">
          Loading...
        </div>
      ) : (

        <>

          {activeTab === "dashboard" && stats && (
            <div className="grid sm:grid-cols-2 xl:grid-cols-3 gap-5">
              <StatCard
                title="Active Users"
                value={stats.total_users}
                icon={Users}
              />
              <StatCard
                title="Archived Users"
                value={stats.archived_users}
                icon={Archive}
              />
              <StatCard
                title="Active Predictions"
                value={stats.total_history}
                icon={History}
              />
              <StatCard
                title="Archived Predictions"
                value={stats.archived_history}
                icon={Archive}
              />
              <StatCard
                title="Pending Restore Requests"
                value={stats.pending_restore_requests}
                icon={ClipboardCheck}
              />
            </div>
          )}


          {activeTab === "users" && (
            <div className="bg-white rounded-2xl border overflow-x-auto">
              <table className="w-full text-left">
                <thead className="bg-gray-50 text-sm text-gray-600">
                  <tr>
                    <th className="p-4">Name</th>
                    <th className="p-4">Email</th>
                    <th className="p-4">Role</th>
                    <th className="p-4">Status</th>
                    <th className="p-4">Created</th>
                    <th className="p-4">Action</th>
                  </tr>
                </thead>

                <tbody>
                  {data.map((user) => (
                    <tr key={user.id} className="border-t">
                      <td className="p-4 font-semibold">{user.name}</td>
                      <td className="p-4 text-sm">{user.email}</td>
                      <td className="p-4 capitalize">{user.role}</td>
                      <td className="p-4">
                        {user.is_deleted ? "Deactivated" : "Active"}
                      </td>
                      <td className="p-4 text-sm">
                        {formatDate(user.created_at)}
                      </td>
                      <td className="p-4">
                        {user.role !== "admin" && (
                          <button
                            onClick={() => handleUserAction(user)}
                            disabled={workingId === user.id}
                            className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-semibold ${
                              user.is_deleted
                                ? "bg-green-100 text-green-700"
                                : "bg-red-100 text-red-700"
                            }`}
                          >
                            {user.is_deleted
                              ? <UserCheck size={16} />
                              : <UserX size={16} />}
                            {user.is_deleted ? "Activate" : "Deactivate"}
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {data.length === 0 && (
                <p className="p-8 text-center text-gray-500">
                  No users found.
                </p>
              )}
            </div>
          )}


          {activeTab === "history" && (
            <div className="bg-white rounded-2xl border overflow-x-auto">
              <table className="w-full text-left">
                <thead className="bg-gray-50 text-sm text-gray-600">
                  <tr>
                    <th className="p-4">Image</th>
                    <th className="p-4">User</th>
                    <th className="p-4">Email</th>
                    <th className="p-4">Mode</th>
                    <th className="p-4">Confidence</th>
                    <th className="p-4">Date</th>
                  </tr>
                </thead>

                <tbody>
                  {data.map((item) => (
                    <tr key={item.id} className="border-t">
                      <td className="p-4">
                        <ImagePreview value={item.image} />
                      </td>
                      <td className="p-4">{item.name || "—"}</td>
                      <td className="p-4">{item.email}</td>
                      <td className="p-4 capitalize">
                        {item.prediction_type || "—"}
                      </td>
                      <td className="p-4">{item.confidence}%</td>
                      <td className="p-4 text-sm">
                        {formatDate(item.date)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}


          {activeTab === "backups" && (
            <div className="bg-white rounded-2xl border overflow-x-auto">
              <table className="w-full text-left">
                <thead className="bg-gray-50 text-sm text-gray-600">
                  <tr>
                    <th className="p-4">Type</th>
                    <th className="p-4">Name / Email</th>
                    <th className="p-4">Image</th>
                    <th className="p-4">Confidence</th>
                    <th className="p-4">Reason</th>
                    <th className="p-4">Status</th>
                  </tr>
                </thead>

                <tbody>
                  {data.map((item, index) => (
                    <tr
                      key={`${item.backup_type}-${item.backup_id}`}
                      className="border-t"
                    >
                      <td className="p-4">{item.backup_type}</td>
                      <td className="p-4">
                        {item.name || item.email || "—"}
                      </td>
                      <td className="p-4">
                        {item.backup_type === "History"
                          ? <ImagePreview value={item.image} />
                          : "—"}
                      </td>
                      <td className="p-4">
                        {item.confidence != null
                          ? `${item.confidence}%`
                          : "—"}
                      </td>
                      <td className="p-4 text-sm">
                        {item.backup_reason || "—"}
                      </td>
                      <td className="p-4">{item.restore_status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}


          {activeTab === "requests" && (
            <div className="bg-white rounded-2xl border overflow-x-auto">
              <table className="w-full text-left">
                <thead className="bg-gray-50 text-sm text-gray-600">
                  <tr>
                    <th className="p-4">User</th>
                    <th className="p-4">Email</th>
                    <th className="p-4">Image</th>
                    <th className="p-4">Confidence</th>
                    <th className="p-4">Requested</th>
                    <th className="p-4">Status</th>
                    <th className="p-4">Review</th>
                  </tr>
                </thead>

                <tbody>
                  {data.map((item) => (
                    <tr key={item.request_id} className="border-t">
                      <td className="p-4">{item.user_name || "—"}</td>
                      <td className="p-4">{item.email || "—"}</td>
                      <td className="p-4">
                        <ImagePreview value={item.image} />
                      </td>
                      <td className="p-4">
                        {item.confidence != null
                          ? `${item.confidence}%`
                          : "—"}
                      </td>
                      <td className="p-4 text-sm">
                        {formatDate(item.requested_at)}
                      </td>
                      <td className="p-4">{item.request_status}</td>
                      <td className="p-4">
                        {item.request_status === "Pending" && (
                          <div className="flex gap-2">
                            <button
                              onClick={() =>
                                handleRestoreReview(item.request_id, "approve")
                              }
                              disabled={workingId === item.request_id}
                              className="p-2 bg-green-100 text-green-700 rounded-lg"
                              title="Approve"
                            >
                              <Check size={18} />
                            </button>

                            <button
                              onClick={() =>
                                handleRestoreReview(item.request_id, "reject")
                              }
                              disabled={workingId === item.request_id}
                              className="p-2 bg-red-100 text-red-700 rounded-lg"
                              title="Reject"
                            >
                              <X size={18} />
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {data.length === 0 && (
                <p className="p-8 text-center text-gray-500">
                  No restore requests found.
                </p>
              )}
            </div>
          )}


          {activeTab === "activity" && (
            <div className="bg-white rounded-2xl border overflow-x-auto">
              <table className="w-full text-left">
                <thead className="bg-gray-50 text-sm text-gray-600">
                  <tr>
                    <th className="p-4">Admin ID</th>
                    <th className="p-4">Action</th>
                    <th className="p-4">Target</th>
                    <th className="p-4">Details</th>
                    <th className="p-4">Date</th>
                  </tr>
                </thead>

                <tbody>
                  {data.map((item) => (
                    <tr key={item.activity_id} className="border-t">
                      <td className="p-4">{item.admin_id}</td>
                      <td className="p-4 font-semibold">
                        {item.action}
                      </td>
                      <td className="p-4">
                        {item.target_type || "—"} #{item.target_id || ""}
                      </td>
                      <td className="p-4 text-sm">
                        {item.details || "—"}
                      </td>
                      <td className="p-4 text-sm">
                        {formatDate(item.activity_date)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

        </>
      )}

    </div>
  );
}
