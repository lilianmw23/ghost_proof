import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { 
  Search, 
  Shield, 
  Target, 
  Users, 
  Award, 
  Globe,
  Heart,
  Zap,
  ArrowRight,
  CheckCircle,
  ChevronDown,
  User,
  Building2
} from 'lucide-react';

const AboutPage = () => {
  const navigate = useNavigate();
  const [isPricingDropdownOpen, setIsPricingDropdownOpen] = useState(false);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      const target = event.target as Element;
      // Only close if clicking outside the dropdown and not on dropdown items
      if (isPricingDropdownOpen && !target.closest('.pricing-dropdown')) {
        setIsPricingDropdownOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isPricingDropdownOpen]);

  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <button
                onClick={() => navigate('/')}
                className="flex items-center space-x-3 hover:opacity-80 transition-opacity"
              >
                <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                  <Search className="w-6 h-6 text-white" />
                </div>
                <div className="flex flex-col">
                  <span className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                    JobFinder AI
                  </span>
                  <span className="text-xs text-gray-500 -mt-1">Powered by AI</span>
                </div>
              </button>
            </div>
            
            <div className="hidden md:flex items-center space-x-8">
              {/* Pricing Dropdown */}
              <div className="relative">
                <button 
                  onClick={() => setIsPricingDropdownOpen(!isPricingDropdownOpen)}
                  className="flex items-center space-x-1 text-gray-600 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
                >
                  <span>Pricing</span>
                  <ChevronDown className={`w-4 h-4 transition-transform duration-200 ${isPricingDropdownOpen ? 'rotate-180' : ''}`} />
                </button>
                
                {isPricingDropdownOpen && (
                  <div className="pricing-dropdown absolute top-full left-0 mt-2 w-64 bg-white rounded-xl shadow-lg border border-gray-200 py-2 z-50">
                    {/* Job Seeker Pricing */}
                    <div 
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        console.log('Job Seeker Pricing clicked - navigating to /subscribe?plan=job-seeker-premium');
                        navigate('/subscribe?plan=job-seeker-premium');
                        setIsPricingDropdownOpen(false);
                      }}
                      className="px-4 py-3 hover:bg-gray-50 cursor-pointer transition-colors border-b border-gray-100"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center">
                          <User className="w-4 h-4 text-white" />
                        </div>
                        <div className="flex-1">
                          <h4 className="font-semibold text-gray-900">Job Seeker Pricing</h4>
                          <p className="text-sm text-gray-600">$5.99/month</p>
                        </div>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        Access verified jobs, AI matching, notifications
                      </p>
                    </div>
                    
                    {/* Employer Pricing */}
                    <div 
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        console.log('Employer Pricing clicked - navigating to /employer/pricing');
                        navigate('/employer/pricing');
                        setIsPricingDropdownOpen(false);
                      }}
                      className="px-4 py-3 hover:bg-gray-50 cursor-pointer transition-colors"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-emerald-600 rounded-lg flex items-center justify-center">
                          <Building2 className="w-4 h-4 text-white" />
                        </div>
                        <div className="flex-1">
                          <h4 className="font-semibold text-gray-900">Employer Pricing</h4>
                          <p className="text-sm text-gray-600">Starting at $29/month</p>
                        </div>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        Post verified jobs, access talent pool, analytics
                      </p>
                    </div>
                  </div>
                )}
              </div>
              
              <button 
                onClick={() => navigate('/about')}
                className="text-blue-600 font-semibold transition-colors bg-transparent border-none cursor-pointer"
              >
                About
              </button>
            </div>
            
            <div className="flex items-center space-x-4">
              <Button
                onClick={() => navigate('/job-seeker/login')}
                variant="ghost"
                className="text-gray-600 hover:text-gray-900"
              >
                Job Seeker Login
              </Button>
              <Button
                onClick={() => navigate('/employer/login')}
                variant="ghost"
                className="text-gray-600 hover:text-gray-900"
              >
                Employer Login
              </Button>
              <Button
                onClick={() => navigate('/subscribe')}
                className="bg-blue-600 hover:bg-blue-700 text-white"
              >
                Get Started
              </Button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gradient-to-br from-blue-50 to-indigo-50">
        <div className="max-w-4xl mx-auto text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            About JobFinder AI
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            We're on a mission to eliminate ghost jobs and create a more transparent, 
            trustworthy job market powered by artificial intelligence.
          </p>
        </div>
      </section>

      {/* Mission Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-4xl font-bold text-gray-900 mb-6">
                Our Mission
              </h2>
              <p className="text-lg text-gray-600 mb-6">
                Every year, millions of job seekers waste time applying to fake or expired job postings. 
                We're building the technology to end this problem once and for all.
              </p>
              <p className="text-lg text-gray-600 mb-6">
                JobFinder AI uses advanced machine learning to verify job postings in real-time, 
                ensuring that every job you see is legitimate, active, and worth your time.
              </p>
              <div className="flex items-center space-x-4">
                <Button
                  onClick={() => navigate('/job-search')}
                  className="bg-blue-600 hover:bg-blue-700 text-white"
                >
                  Try Our AI
                  <ArrowRight className="ml-2 w-4 h-4" />
                </Button>
              </div>
            </div>
            <div className="relative">
              <div className="bg-gradient-to-br from-blue-600 to-purple-600 rounded-2xl p-8 text-white">
                <Target className="w-16 h-16 text-white/80 mx-auto mb-6" />
                <h3 className="text-2xl font-bold mb-4 text-center">Transparency First</h3>
                <p className="text-blue-100 text-center">
                  We believe in complete transparency. Our AI shows you exactly why a job posting 
                  is legitimate or flagged as suspicious.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Values Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gray-50">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Our Values
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              The principles that guide everything we do
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white rounded-xl p-8 shadow-lg border border-gray-200">
              <Shield className="w-12 h-12 text-blue-600 mb-4" />
              <h3 className="text-xl font-bold text-gray-900 mb-3">Trust & Security</h3>
              <p className="text-gray-600">
                We prioritize the security and privacy of our users' data, ensuring that 
                your information is protected at every step.
              </p>
            </div>
            
            <div className="bg-white rounded-xl p-8 shadow-lg border border-gray-200">
              <Heart className="w-12 h-12 text-purple-600 mb-4" />
              <h3 className="text-xl font-bold text-gray-900 mb-3">User-Centric</h3>
              <p className="text-gray-600">
                Every feature we build is designed with our users in mind. We listen, 
                iterate, and improve based on your feedback.
              </p>
            </div>
            
            <div className="bg-white rounded-xl p-8 shadow-lg border border-gray-200">
              <Zap className="w-12 h-12 text-green-600 mb-4" />
              <h3 className="text-xl font-bold text-gray-900 mb-3">Innovation</h3>
              <p className="text-gray-600">
                We're constantly pushing the boundaries of what AI can do to solve 
                real-world problems in the job market.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Team Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Our Team
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Meet the passionate people behind JobFinder AI
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-24 h-24 bg-gradient-to-br from-blue-600 to-purple-600 rounded-full mx-auto mb-4 flex items-center justify-center">
                <Users className="w-12 h-12 text-white" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-2">AI Engineers</h3>
              <p className="text-gray-600">
                Building the most advanced job verification algorithms in the industry
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-24 h-24 bg-gradient-to-br from-green-600 to-blue-600 rounded-full mx-auto mb-4 flex items-center justify-center">
                <Award className="w-12 h-12 text-white" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-2">Product Team</h3>
              <p className="text-gray-600">
                Creating intuitive experiences that make job searching effortless
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-24 h-24 bg-gradient-to-br from-purple-600 to-pink-600 rounded-full mx-auto mb-4 flex items-center justify-center">
                <Globe className="w-12 h-12 text-white" />
              </div>
              <h3 className="text-xl font-bold text-gray-900 mb-2">Customer Success</h3>
              <p className="text-gray-600">
                Ensuring every user gets the support they need to succeed
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gray-50">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Our Impact
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              The numbers that show our commitment to transforming the job market
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="text-4xl font-bold text-blue-600 mb-2">10,000+</div>
              <div className="text-gray-600">Active Users</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-green-600 mb-2">50,000+</div>
              <div className="text-gray-600">Jobs Verified</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-purple-600 mb-2">99.8%</div>
              <div className="text-gray-600">Accuracy Rate</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-orange-600 mb-2">24/7</div>
              <div className="text-gray-600">AI Monitoring</div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gradient-to-br from-blue-600 to-purple-600">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-white mb-6">
            Ready to join the revolution?
          </h2>
          <p className="text-xl text-blue-100 mb-8">
            Experience the future of job searching with AI-powered verification
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              onClick={() => navigate('/job-search')}
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100 px-8 py-4 text-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-300"
            >
              Try Free Job Search
              <ArrowRight className="ml-2 w-5 h-5" />
            </Button>
            <Button
              onClick={() => navigate('/subscribe')}
              size="lg"
              variant="outline"
              className="border-2 border-white text-white hover:bg-white hover:text-blue-600 px-8 py-4 text-lg font-semibold transition-all duration-300"
            >
              View Plans
            </Button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center space-x-3 mb-4">
                <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-xl flex items-center justify-center">
                  <Search className="w-6 h-6 text-white" />
                </div>
                <span className="text-xl font-bold">JobFinder AI</span>
              </div>
              <p className="text-gray-400">
                AI-powered job verification that eliminates ghost jobs and saves you time.
              </p>
            </div>
            
            <div>
              <h3 className="font-semibold mb-4">Product</h3>
              <ul className="space-y-2 text-gray-400">
                <li><button onClick={() => navigate('/')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Features</button></li>
                <li><button onClick={() => navigate('/subscribe')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Pricing</button></li>
                <li><button onClick={() => navigate('/job-search')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Job Search</button></li>
              </ul>
            </div>
            
            <div>
              <h3 className="font-semibold mb-4">Company</h3>
              <ul className="space-y-2 text-gray-400">
                <li><button onClick={() => navigate('/about')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">About</button></li>
                <li><button onClick={() => navigate('/privacy-policy')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Privacy Policy</button></li>
                <li><button onClick={() => navigate('/terms-of-service')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Terms of Service</button></li>
              </ul>
            </div>
            
            <div>
              <h3 className="font-semibold mb-4">Support</h3>
              <ul className="space-y-2 text-gray-400">
                <li><button onClick={() => navigate('/job-seeker/login')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Job Seeker Login</button></li>
                <li><button onClick={() => navigate('/employer/login')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Employer Login</button></li>
                <li><button onClick={() => navigate('/subscribe')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Get Started</button></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-12 pt-8 text-center text-gray-400">
            <p>© 2025 JobFinder AI. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default AboutPage; 