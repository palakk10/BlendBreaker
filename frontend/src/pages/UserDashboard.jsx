import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { Trash2, Calendar, Percent, Image as ImageIcon, ScanSearch } from 'lucide-react';

export default function UserDashboard() {
  const [history, setHistory] = useState([]);
  const { user } = useAuth();

  const fetchHistory = async () => {
    try {
      const res = await api.get('/history');
      setHistory(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => { fetchHistory(); }, []);

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this detection?")) return;
    await api.delete(`/history/${id}`);
    setHistory(history.filter(item => item.id !== id));
  };

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <div className="bg-gradient-to-r from-green-700 to-emerald-900 rounded-2xl p-8 text-white flex justify-between items-center shadow-lg">
        <div>
          <h1 className="text-3xl font-bold mb-1">Welcome, {user?.name}!</h1>
          <p className="text-green-100">Here is your AI detection history.</p>
        </div>
        <Link to="/detect" className="bg-white text-green-800 px-5 py-2.5 rounded-xl font-bold flex items-center gap-2 hover:bg-gray-100 transition">
          <ScanSearch className="w-5 h-5" /> New Detection
        </Link>
      </div>

      <div>
        <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          <ImageIcon className="w-5 h-5 text-gray-500" /> Past Detections ({history.length})
        </h2>
        
        {history.length === 0 ? (
          <div className="bg-white p-12 rounded-2xl text-center border border-gray-100">
            <p className="text-gray-500 mb-4">You haven't detected anything yet.</p>
            <Link to="/detect" className="text-green-600 font-bold hover:underline">Start Analyzing</Link>
          </div>
        ) : (
          <div className="grid md:grid-cols-3 gap-6">
            {history.map(item => (
              <div key={item.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                <div className="relative h-44 bg-black">
                  <img src={item.image} className="w-full h-full object-contain" />
                  <button onClick={() => handleDelete(item.id)} className="absolute top-2 right-2 bg-red-500 p-1.5 rounded-lg text-white"><Trash2 className="w-4 h-4"/></button>
                </div>
                <div className="p-3 flex justify-between text-sm font-semibold text-gray-700">
                  <span className="flex items-center gap-1"><Percent className="w-4 h-4 text-green-600"/> {item.confidence}%</span>
                  <span className="flex items-center gap-1 text-gray-400"><Calendar className="w-4 h-4"/> {new Date(item.date).toLocaleDateString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}