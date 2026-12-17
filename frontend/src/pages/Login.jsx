
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { Leaf, ArrowLeft } from 'lucide-react';

export default function Login() {
  const [isLogin, setIsLogin] = useState(true);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [gender, setGender] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isLogin) {
        const loggedInUser = await login(email, password);

        // Redirect according to user role
        if (loggedInUser.role === 'admin') {
          navigate('/admin', { replace: true });
        } else {
          navigate('/dashboard', { replace: true });
        }

      } else {
        await api.post('/signup', {
          name,
          email,
          gender,
          password
        });

        alert('Account created successfully! Please Sign In.');

        setIsLogin(true);
        setPassword('');
      }

    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Something went wrong. Check backend terminal.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">

      <nav className="bg-white/80 backdrop-blur-md border-b border-gray-100 sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">

          <Link to="/" className="flex items-center gap-3 cursor-pointer">
            <div className="bg-green-600 p-2.5 rounded-xl text-white shadow-lg shadow-green-700/20">
              <Leaf className="w-5 h-5" />
            </div>

            <div>
              <h1 className="text-xl font-extrabold text-gray-900 leading-tight">
                BlendBreaker
              </h1>
              <p className="text-[10px] text-green-700 font-bold tracking-widest uppercase">
                Reveal What's Hidden
              </p>
            </div>
          </Link>

          <Link
            to="/"
            className="text-sm font-semibold text-gray-600 hover:text-green-700 flex items-center gap-1 transition"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Home
          </Link>

        </div>
      </nav>

      <div className="flex-1 flex items-center justify-center p-6 mt-8">

        <div className="bg-white p-8 rounded-2xl shadow-xl w-full max-w-md border border-gray-100">

          <div className="flex justify-center mb-6">
            <div className="bg-green-600 p-3 rounded-xl text-white shadow-lg shadow-green-600/30">
              <Leaf className="w-8 h-8" />
            </div>
          </div>

          <h2 className="text-2xl font-bold text-center text-gray-800 mb-2">
            {isLogin ? 'Welcome Back' : 'Create Account'}
          </h2>

          <p className="text-center text-gray-500 text-sm mb-8">
            {isLogin
              ? 'Sign in to access your dashboard'
              : 'Join BlendBreaker to detect camouflaged objects'}
          </p>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-600 p-3 rounded-lg text-sm mb-6">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">

            {!isLogin && (
              <>
                <div>
                  <label className="block text-sm font-semibold text-gray-600 mb-1">
                    Full Name
                  </label>

                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                    className="w-full px-4 py-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 outline-none transition-all"
                    placeholder="e.g. Drashti"
                  />
                </div>

                <div>
                  <label className="block text-sm font-semibold text-gray-600 mb-1">
                    Gender
                  </label>

                  <select
                    value={gender}
                    onChange={(e) => setGender(e.target.value)}
                    required
                    className="w-full px-4 py-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 outline-none bg-white transition-all"
                  >
                    <option value="" disabled>Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
              </>
            )}

            <div>
              <label className="block text-sm font-semibold text-gray-600 mb-1">
                Email Address
              </label>

              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full px-4 py-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 outline-none transition-all"
                placeholder="drashti08@gmail.com"
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-600 mb-1">
                Password
              </label>

              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full px-4 py-2.5 border border-gray-200 rounded-xl focus:ring-2 focus:ring-green-500 outline-none transition-all"
                placeholder="••••••••"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-green-700 text-white py-3 rounded-xl font-bold hover:bg-green-800 transition shadow-md shadow-green-700/20 mt-2 disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {loading
                ? 'Please wait...'
                : isLogin
                  ? 'Sign In'
                  : 'Sign Up'}
            </button>

          </form>

          <p className="text-center text-sm text-gray-500 mt-6">
            {isLogin
              ? "Don't have an account? "
              : "Already have an account? "}

            <button
              onClick={() => {
                setIsLogin(!isLogin);
                setError('');
              }}
              className="text-green-700 font-bold hover:underline"
            >
              {isLogin ? 'Sign Up' : 'Sign In'}
            </button>
          </p>

        </div>
      </div>
    </div>
  );
}
