import { ShieldCheck, Leaf, Target, Bug, Bird, Crosshair, CheckCircle } from 'lucide-react';

export default function About() {
  return (
    <div className="bg-gray-50 min-h-screen">
      
      {/* Premium Hero Section */}
      <div className="relative bg-gray-900 py-24 px-6 overflow-hidden">
        <div className="absolute inset-0 opacity-20">
          <img src="https://images.unsplash.com/photo-1448375240586-882707db888b?auto=format&fit=crop&q=80&w=1920" className="w-full h-full object-cover" alt="Forest Background" />
        </div>
        <div className="absolute inset-0 bg-gradient-to-t from-gray-900 via-gray-900/80 to-transparent"></div>
        
        <div className="relative max-w-4xl mx-auto text-center text-white z-10">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-green-500/20 border border-green-500/30 text-green-300 text-sm font-semibold mb-6 backdrop-blur-md">
            <Leaf className="w-4 h-4" /> Our Mission
          </div>
          <h1 className="text-4xl md:text-6xl font-extrabold mb-6 tracking-tight leading-tight">
            Revealing the <span className="text-transparent bg-clip-text bg-gradient-to-r from-green-400 to-emerald-300">Invisible</span>
          </h1>
          <p className="text-lg md:text-xl text-gray-300 max-w-2xl mx-auto leading-relaxed">
            BlendBreaker is an advanced AI-powered computer vision system designed to break the boundaries of human perception and detect perfectly camouflaged objects in complex environments.
          </p>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6 py-20">
        
        {/* The Problem & Solution Section */}
        <div className="grid md:grid-cols-2 gap-12 items-center mb-32">
          <div className="space-y-6">
            <h2 className="text-3xl font-bold text-gray-900 leading-tight">
              Nature's Perfect Disguise, <br/>
              <span className="text-green-700">Decoded by AI.</span>
            </h2>
            <p className="text-gray-600 text-lg leading-relaxed">
              In the wild, survival often depends on remaining unseen. Animals, insects, and even military personnel use advanced camouflage to blend into their surroundings. Traditional computer vision models struggle here because they look for clear boundaries.
            </p>
            <p className="text-gray-600 text-lg leading-relaxed">
              BlendBreaker uses <strong className="text-gray-900">YOLOv8 Segmentation</strong> to analyze subtle textures, anomalous edges, and color distributions. We don't just look for objects; we look for the tiny mistakes in nature's disguise.
            </p>
            <ul className="space-y-3 pt-4">
              {['High-resolution segmentation masks', 'Real-time bounding box localization', 'Advanced camouflage difficulty scoring'].map((item, i) => (
                <li key={i} className="flex items-center gap-3 text-gray-700 font-medium">
                  <CheckCircle className="w-5 h-5 text-green-500" /> {item}
                </li>
              ))}
            </ul>
          </div>
          
          <div className="relative">
            <div className="absolute -inset-4 bg-green-100 rounded-[2rem] transform rotate-3"></div>
            <div className="relative rounded-[2rem] overflow-hidden shadow-2xl border border-gray-100">
              <img 
                src="https://images.unsplash.com/photo-1511497584788-876760111969?auto=format&fit=crop&q=80&w=800" 
                alt="Dense Forest" 
                className="w-full h-[400px] object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-transparent flex items-end p-6">
                <div className="bg-white/10 backdrop-blur-md border border-white/20 p-4 rounded-xl">
                  <p className="text-white font-semibold text-sm">Can you spot the hidden animal in this forest?</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        

        {/* Vision Banner */}
        <div className="mt-32 bg-gray-900 rounded-[3rem] p-12 md:p-20 relative overflow-hidden text-center shadow-2xl">
          <div className="absolute inset-0 opacity-10">
            <img src="https://images.unsplash.com/photo-1518495973542-4542c06a5843?auto=format&fit=crop&q=80&w=1920" className="w-full h-full object-cover" alt="Forest" />
          </div>
          <div className="relative z-10">
            <ShieldCheck className="w-16 h-16 text-green-400 mx-auto mb-8" />
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-6">Our Vision</h2>
            <p className="text-xl md:text-2xl text-gray-300 max-w-3xl mx-auto italic font-light">
              "To make difficult-to-see visual patterns easier to identify with AI-assisted computer vision, bridging the gap between human perception and machine precision."
            </p>
          </div>
        </div>

      </div>
    </div>
  );
}