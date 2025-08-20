import React from 'react';
import { Play } from 'lucide-react';

const VideoHero: React.FC = () => {
  return (
    <div className="relative bg-white/70 backdrop-blur rounded-3xl border border-gray-200 shadow-xl overflow-hidden">
      <div className="p-6 md:p-10">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="text-xs uppercase tracking-wider text-blue-600 font-semibold mb-2">See It In Action</div>
          <h3 className="text-2xl md:text-3xl font-black text-gray-900">Watch How JobFinder AI Works</h3>
          <p className="text-gray-600 mt-2">See our AI verification system in action with a narrated walkthrough.</p>
        </div>

        {/* Video Placeholder */}
        <div className="relative bg-gradient-to-br from-blue-600 via-purple-600 to-indigo-600 rounded-2xl overflow-hidden">
          <div className="aspect-video flex items-center justify-center">
            <div className="text-center text-white">
              <div className="w-24 h-24 bg-white/20 rounded-full flex items-center justify-center mx-auto mb-6">
                <Play className="w-12 h-12" />
              </div>
              <h4 className="text-3xl font-bold mb-3">Video Coming Soon</h4>
              <p className="text-xl text-blue-100 mb-6">Narrated demo showing our app in action</p>
              <div className="inline-flex items-center space-x-2 bg-white/20 rounded-full px-6 py-3">
                <span className="font-semibold">2 Minutes</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default VideoHero; 