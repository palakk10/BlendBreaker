import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Image as ImageIcon, ScanSearch, Percent } from 'lucide-react';

export default function Examples() {
  const [examples, setExamples] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchExamples = async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/examples');
        if (res.ok) {
          const data = await res.json();
          setExamples(data);
        }
      } catch (err) {
        console.error("Failed to fetch examples", err);
      } finally {
        setLoading(false);
      }
    };
    fetchExamples();
  }, []);

  return (
    <div className="max-w-6xl mx-auto py-12 px-6">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-extrabold text-gray-900 mb-4">Camouflage Gallery</h1>
        <p className="text-gray-500 max-w-2xl mx-auto">
          Explore real camouflaged objects detected by our AI model and saved to the community database.
        </p>
      </div>

      {loading ? (
        <div className="text-center py-20 text-gray-500 font-semibold">Loading gallery...</div>
      ) : examples.length === 0 ? (
        <div className="bg-white p-12 rounded-2xl shadow-sm border border-gray-100 text-center">
          <ImageIcon className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <h3 className="text-xl font-bold text-gray-800 mb-2">No Examples Yet</h3>
          <p className="text-gray-500 mb-6">Be the first to detect an object! Your saved images will appear here.</p>
          <Link to="/detect" className="bg-green-700 text-white px-6 py-3 rounded-xl font-bold hover:bg-green-800 transition inline-flex items-center gap-2">
            <ScanSearch className="w-5 h-5" /> Start Detecting
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {examples.map((item) => (
            <div key={item.id} className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden group hover:shadow-lg transition">
              <div className="relative h-56 bg-black flex items-center justify-center">
                <img src={item.image} alt="Camouflage Example" className="w-full h-full object-contain" />
              </div>
              <div className="p-4 flex justify-between items-center bg-gray-50 border-t border-gray-100">
                <div className="flex items-center gap-1.5 text-sm font-bold text-green-700">
                  <Percent className="w-4 h-4" /> {item.confidence}% Match
                </div>
                <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Camouflage</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}