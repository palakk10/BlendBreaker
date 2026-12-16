import { Link, useLocation } from 'react-router-dom'
import { Leaf, LogIn } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const location = useLocation();
  const { user } = useAuth();

  const navLinks = [
    { name: 'Home', path: '/' },
    { name: 'Detect', path: '/detect' },
    { name: 'Examples', path: '/examples' },
    { name: 'About', path: '/about' },
  ]

  return (
    <nav className="bg-white/80 backdrop-blur-md border-b border-gray-100 sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3 cursor-pointer">
          <div className="bg-green-600 p-2.5 rounded-xl text-white shadow-lg shadow-green-700/20">
            <Leaf className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-xl font-extrabold text-gray-900 leading-tight">BlendBreaker</h1>
            <p className="text-[10px] text-green-700 font-bold tracking-widest uppercase">Reveal What's Hidden</p>
          </div>
        </Link>
        
        <div className="hidden md:flex items-center gap-8 text-sm font-semibold text-gray-600">
          {navLinks.map((link) => (
            <Link 
              key={link.name} 
              to={link.path}
              className={`hover:text-green-700 transition ${location.pathname === link.path ? 'text-green-700' : ''}`}
            >
              {link.name}
            </Link>
          ))}
          
          {user ? (
            <Link to="/dashboard" className="flex items-center gap-1.5 bg-green-700 text-white px-4 py-2 rounded-lg hover:bg-green-800 transition">
              {user.name}'s Dashboard
            </Link>
          ) : (
            <Link to="/login" className="flex items-center gap-1 bg-green-700 text-white px-4 py-2 rounded-lg hover:bg-green-800">
              <LogIn className="w-4 h-4" /> Sign In
            </Link>
          )}
        </div>
      </div>
    </nav>
  )
}