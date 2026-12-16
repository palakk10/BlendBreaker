import { Link } from 'react-router-dom'
import { ScanSearch, ShieldCheck, Target, Zap, Layers, Cpu, ArrowRight, CheckCircle2 } from 'lucide-react'

export default function Home() {
  return (
    <div className="bg-gray-50 min-h-screen overflow-hidden">
      
      {/* 1. PREMIUM HERO SECTION */}
      <section className="relative bg-[#0a0a0a] pt-32 pb-40 px-6 overflow-hidden">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-green-500/20 rounded-full blur-[120px] pointer-events-none"></div>
        <div className="absolute bottom-0 right-0 w-[600px] h-[300px] bg-emerald-500/10 rounded-full blur-[100px] pointer-events-none"></div>

        <div className="relative max-w-5xl mx-auto text-center z-10">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/5 border border-white/10 text-green-400 text-xs font-bold uppercase tracking-widest mb-8 backdrop-blur-md">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
            </span>
            AI Model v1.0 Active & Connected
          </div>
          
          <h1 className="text-5xl md:text-7xl font-extrabold text-white mb-8 tracking-tight leading-tight">
            Reveal What's <br/>
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-green-400 via-emerald-400 to-teal-300">
              Truly Hidden.
            </span>
          </h1>
          
          <p className="text-lg md:text-xl text-gray-400 max-w-2xl mx-auto leading-relaxed mb-12">
            An advanced computer vision system designed to detect, localize, and segment camouflaged objects in complex forest environments using state-of-the-art YOLOv8 models.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link to="/detect" className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-green-600 text-white px-8 py-4 rounded-xl font-bold text-lg hover:bg-green-500 transition-all shadow-[0_0_30px_rgba(34,197,94,0.3)] hover:shadow-[0_0_40px_rgba(34,197,94,0.5)]">
              <ScanSearch className="w-5 h-5" /> Start Detection
            </Link>
            <Link to="/about" className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-white/5 border border-white/10 text-white px-8 py-4 rounded-xl font-bold text-lg hover:bg-white/10 transition-all backdrop-blur-md">
              Learn More <ArrowRight className="w-5 h-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* 2. STATS SECTION */}
      <section className="relative z-20 max-w-5xl mx-auto px-6 -mt-20">
        <div className="bg-white rounded-3xl shadow-xl border border-gray-100 p-8 grid grid-cols-3 gap-8 divide-x divide-gray-100">
          <div className="text-center">
            <p className="text-4xl font-extrabold text-gray-900">2000+</p>
            <p className="text-sm font-semibold text-gray-500 mt-1 uppercase tracking-wider">Training Images</p>
          </div>
          <div className="text-center">
            <p className="text-4xl font-extrabold text-green-600">YOLOv8</p>
            <p className="text-sm font-semibold text-gray-500 mt-1 uppercase tracking-wider">Model Architecture</p>
          </div>
          <div className="text-center">
            <p className="text-4xl font-extrabold text-gray-900">100%</p>
            <p className="text-sm font-semibold text-gray-500 mt-1 uppercase tracking-wider">Full Stack</p>
          </div>
        </div>
      </section>

      {/* 3. FEATURES GRID */}
      <section className="max-w-6xl mx-auto px-6 py-32">
        <div className="text-center mb-16">
          <h2 className="text-3xl md:text-4xl font-extrabold text-gray-900 mb-4">Unmatched Capabilities</h2>
          <p className="text-gray-500 max-w-2xl mx-auto text-lg">
            BlendBreaker bridges the gap between human perception and machine precision with advanced deep learning techniques.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <div className="group bg-white p-8 rounded-3xl shadow-sm hover:shadow-2xl border border-gray-100 transition-all duration-300 transform hover:-translate-y-2">
            <div className="w-14 h-14 bg-blue-50 text-blue-600 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <ScanSearch className="w-7 h-7" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-3">Camouflage Detection</h3>
            <p className="text-gray-500 leading-relaxed text-sm">
              Identifies objects that blend seamlessly into complex forest textures, foliage, and backgrounds using advanced edge and texture analysis.
            </p>
          </div>

          <div className="group bg-white p-8 rounded-3xl shadow-sm hover:shadow-2xl border border-gray-100 transition-all duration-300 transform hover:-translate-y-2">
            <div className="w-14 h-14 bg-purple-50 text-purple-600 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <Target className="w-7 h-7" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-3">Precision Localization</h3>
            <p className="text-gray-500 leading-relaxed text-sm">
              Generates pixel-perfect bounding boxes and high-resolution segmentation masks to pinpoint the exact location of the hidden object.
            </p>
          </div>

          <div className="group bg-white p-8 rounded-3xl shadow-sm hover:shadow-2xl border border-gray-100 transition-all duration-300 transform hover:-translate-y-2">
            <div className="w-14 h-14 bg-orange-50 text-orange-600 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <ShieldCheck className="w-7 h-7" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-3">AI-Powered Analysis</h3>
            <p className="text-gray-500 leading-relaxed text-sm">
              Leverages the power of YOLOv8 and PyTorch, trained specifically on camouflaged datasets to understand nature's perfect disguises.
            </p>
          </div>
        </div>
      </section>

      {/* 4. HOW IT WORKS */}
      <section className="bg-white py-24 border-y border-gray-100">
        <div className="max-w-5xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-extrabold text-gray-900 mb-4">How It Works</h2>
            <p className="text-gray-500">Four simple steps to reveal the unseen.</p>
          </div>

          <div className="grid md:grid-cols-4 gap-8 relative">
            <div className="hidden md:block absolute top-8 left-[10%] right-[10%] h-0.5 bg-gray-100 z-0"></div>

            <div className="relative z-10 text-center">
              <div className="w-16 h-16 bg-green-100 text-green-700 rounded-full flex items-center justify-center mx-auto mb-6 border-4 border-white shadow-sm">
                <Layers className="w-6 h-6" />
              </div>
              <h4 className="font-bold text-gray-900 mb-2">1. Upload Image</h4>
              <p className="text-xs text-gray-500">Drag & drop a forest image.</p>
            </div>

            <div className="relative z-10 text-center">
              <div className="w-16 h-16 bg-green-100 text-green-700 rounded-full flex items-center justify-center mx-auto mb-6 border-4 border-white shadow-sm">
                <Cpu className="w-6 h-6" />
              </div>
              <h4 className="font-bold text-gray-900 mb-2">2. AI Processing</h4>
              <p className="text-xs text-gray-500">YOLOv8 analyzes pixels.</p>
            </div>

            <div className="relative z-10 text-center">
              <div className="w-16 h-16 bg-green-100 text-green-700 rounded-full flex items-center justify-center mx-auto mb-6 border-4 border-white shadow-sm">
                <Target className="w-6 h-6" />
              </div>
              <h4 className="font-bold text-gray-900 mb-2">3. Localization</h4>
              <p className="text-xs text-gray-500">Masks are generated.</p>
            </div>

            <div className="relative z-10 text-center">
              <div className="w-16 h-16 bg-green-600 text-white rounded-full flex items-center justify-center mx-auto mb-6 border-4 border-white shadow-lg">
                <Zap className="w-6 h-6" />
              </div>
              <h4 className="font-bold text-gray-900 mb-2">4. View Results</h4>
              <p className="text-xs text-gray-500">Save to dashboard.</p>
            </div>
          </div>
        </div>
      </section>

      {/* 5. CALL TO ACTION */}
      <section className="max-w-5xl mx-auto px-6 py-24">
        <div className="bg-gradient-to-br from-green-800 to-emerald-900 rounded-[3rem] p-12 md:p-20 text-center relative overflow-hidden shadow-2xl">
          <div className="absolute top-0 right-0 w-64 h-64 bg-white opacity-5 rounded-full blur-3xl"></div>
          <div className="relative z-10">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-6">Ready to break the camouflage?</h2>
            <p className="text-green-100 text-lg mb-10 max-w-xl mx-auto">
              Join BlendBreaker today and experience the power of AI-driven computer vision.
            </p>
            <Link to="/login" className="inline-flex items-center gap-2 bg-white text-green-900 px-8 py-4 rounded-xl font-bold text-lg hover:bg-gray-100 transition shadow-xl">
              <CheckCircle2 className="w-5 h-5" /> Create Free Account
            </Link>
          </div>
        </div>
      </section>

    </div>
  )
}