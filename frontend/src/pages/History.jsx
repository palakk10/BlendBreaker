import { useState, useEffect } from 'react';
import { api } from '../services/api';
import { Trash2 } from 'lucide-react';

export default function History() {
  const [history, setHistory] = useState([]);

  const fetchHistory = async () => {
    const res = await api.get('/history');
    setHistory(res.data);
  };

  useEffect(() => { fetchHistory(); }, []);

  const handleDelete = async (id) => {
    await api.delete(`/history/${id}`);
    fetchHistory();
  };

  return (
    <div className="max-w-5xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Full Detection History</h2>
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-gray-50 border-b border-gray-100 text-gray-600 text-sm">
              <th className="p-4 font-semibold">Image</th>
              <th className="p-4 font-semibold">Confidence</th>
              <th className="p-4 font-semibold">Date</th>
              <th className="p-4 font-semibold">Action</th>
            </tr>
          </thead>
          <tbody>
            {history.map(item => (
              <tr key={item.id} className="border-b border-gray-50 hover:bg-gray-50">
                <td className="p-4"><img src={item.image} className="w-16 h-12 object-cover rounded" /></td>
                <td className="p-4 font-bold text-green-700">{item.confidence}%</td>
                <td className="p-4 text-gray-500 text-sm">{new Date(item.date).toLocaleString()}</td>
                <td className="p-4">
                  <button onClick={() => handleDelete(item.id)} className="text-red-500 hover:bg-red-50 p-2 rounded-lg"><Trash2 className="w-4 h-4"/></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}