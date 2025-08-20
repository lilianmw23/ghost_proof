import React, { useRef, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { 
  Search, 
  User, 
  Building2, 
  Target, 
  Shield, 
  Star, 
  CheckCircle, 
  TrendingUp,
  ArrowRight,
  Zap,
  Globe,
  Users,
  Clock,
  Award,
  ChevronDown
} from 'lucide-react';
import VideoHero from '../components/VideoHero';

const LandingPage = () => {
  const navigate = useNavigate();
  const [isPricingDropdownOpen, setIsPricingDropdownOpen] = useState(false);
  const heroRef = useRef<HTMLDivElement>(null);
  const featuresRef = useRef<HTMLDivElement>(null);
  const demoRef = useRef<HTMLDivElement>(null);
  const pricingRef = useRef<HTMLDivElement>(null);
  const statsRef = useRef<HTMLDivElement>(null);
  const footerRef = useRef<HTMLDivElement>(null);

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

  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('animate-in');
        }
      });
    }, { threshold: 0.1 });

    const sections = [heroRef.current, featuresRef.current, demoRef.current, pricingRef.current, statsRef.current, footerRef.current];
    sections.forEach(section => {
      if (section) observer.observe(section);
    });

    return () => observer.disconnect();
  }, []);

  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                <Search className="w-6 h-6 text-white" />
              </div>
              <div className="flex flex-col">
                <span className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                  JobFinder AI
                </span>
                <span className="text-xs text-gray-500 -mt-1">Powered by AI</span>
              </div>
            </div>
            
            <div className="hidden md:flex items-center space-x-8">
              <button 
                onClick={() => navigate('/features')}
                className="text-gray-600 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
              >
                Features
              </button>
              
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
                className="text-gray-600 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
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
      <section ref={heroRef} className="py-20 px-4 sm:px-6 lg:px-8 opacity-0 translate-y-20 transition-all duration-1000 ease-out">
        <div className="max-w-7xl mx-auto text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6 leading-tight">
            Stop Wasting Time on
            <span className="bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent"> Fake Jobs</span>
          </h1>
          
          <p className="text-xl md:text-2xl text-gray-600 mb-8 max-w-3xl mx-auto leading-relaxed">
            Our AI works quietly in the background, verifying every job posting to ensure it's real, 
            open, and worth your time.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
            <Button
              onClick={() => navigate('/job-search')}
              size="lg"
              className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 text-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-300 transform hover:scale-105"
            >
              Start Your Job Search
              <ArrowRight className="ml-2 w-5 h-5" />
            </Button>
            
            <Button
              onClick={() => navigate('/subscribe?plan=job-seeker-premium')}
              variant="outline"
              size="lg"
              className="border-2 border-gray-300 text-gray-700 hover:border-blue-600 hover:text-blue-600 px-8 py-4 text-lg font-semibold transition-all duration-300"
            >
              View Pricing
            </Button>
          </div>
          
          <div className="flex items-center justify-center space-x-8 text-sm text-gray-500">
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-green-500" />
              <span>AI-powered verification</span>
            </div>
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-green-500" />
              <span>Real-time updates</span>
            </div>
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-green-500" />
              <span>Trusted by 10,000+ users</span>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section ref={featuresRef} className="py-20 px-4 sm:px-6 lg:px-8 bg-gray-50 opacity-0 translate-y-20 transition-all duration-1000 ease-out">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              JobFinder AI makes secure job searching easy
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Achieve point-to-point job verification that enforces quality and authenticity.
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-200 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2">
              <div className="w-16 h-16 bg-blue-100 rounded-2xl flex items-center justify-center mb-6">
                <Shield className="w-8 h-8 text-blue-600" />
              </div>
              <h3 className="text-2xl font-bold text-gray-900 mb-4">AI Verification</h3>
              <p className="text-gray-600 leading-relaxed">
                Every job is automatically verified using advanced AI to ensure it's real, 
                accepting applications, and worth your time.
              </p>
            </div>
            
            <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-200 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2">
              <div className="w-16 h-16 bg-green-100 rounded-2xl flex items-center justify-center mb-6">
                <Target className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-2xl font-bold text-gray-900 mb-4">Smart Matching</h3>
              <p className="text-gray-600 leading-relaxed">
                Our AI finds opportunities that perfectly match your skills and experience, 
                saving you hours of manual searching.
              </p>
            </div>
            
            <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-200 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2">
              <div className="w-16 h-16 bg-purple-100 rounded-2xl p-8 shadow-lg border border-gray-200 hover:shadow-xl transition-all duration-300 transform hover:-translate-y-2">
                <CheckCircle className="w-8 h-8 text-purple-600" />
              </div>
              <h3 className="text-2xl font-bold text-gray-900 mb-4">Application Tracker</h3>
              <p className="text-gray-600 leading-relaxed">
                Never lose track of where you've applied. Get status updates and reminders 
                for every application in one place.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Demo Section */}
      <section ref={demoRef} className="py-20 px-4 sm:px-6 lg:px-8 opacity-0 translate-y-20 transition-all duration-1000 ease-out">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              See how it works
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Watch our AI in action as it verifies job postings and eliminates ghost jobs.
            </p>
          </div>
          
          <div className="relative">
            <VideoHero />
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section ref={statsRef} className="py-20 px-4 sm:px-6 lg:px-8 bg-gray-50 opacity-0 translate-y-20 transition-all duration-1000 ease-out">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Trusted by job seekers worldwide
            </h2>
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

      {/* Employer CTA Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gradient-to-br from-blue-50 to-indigo-50">
        <div className="max-w-6xl mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-4xl font-bold text-gray-900 mb-6">
                Ready to post legitimate jobs?
              </h2>
              <p className="text-xl text-gray-600 mb-6">
                Join thousands of employers who trust JobFinder AI to verify their job postings and attract quality candidates.
              </p>
              <div className="space-y-4">
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
                  <span className="text-gray-700">AI-powered job verification</span>
                </div>
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
                  <span className="text-gray-700">Build trust with job seekers</span>
                </div>
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
                  <span className="text-gray-700">Access premium talent pool</span>
                </div>
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
                  <span className="text-gray-700">Comprehensive analytics dashboard</span>
                </div>
              </div>
              <div className="mt-8">
                <Button
                  onClick={() => navigate('/pricing')}
                  size="lg"
                  className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 text-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-300 transform hover:scale-105"
                >
                  Start Posting Jobs
                  <ArrowRight className="ml-2 w-5 h-5" />
                </Button>
              </div>
            </div>
            <div className="relative">
              <div className="bg-white rounded-2xl p-8 shadow-xl border border-gray-200">
                <div className="text-center mb-6">
                  <Building2 className="w-16 h-16 text-blue-600 mx-auto mb-4" />
                  <h3 className="text-2xl font-bold text-gray-900 mb-2">Basic Plan</h3>
                  <p className="text-gray-600">Perfect for growing companies</p>
                </div>
                <div className="space-y-4 mb-8">
                  <div className="flex items-center justify-between">
                    <span className="text-gray-700">Job Postings</span>
                    <span className="font-semibold text-gray-900">Up to 10/month</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-700">AI Verification</span>
                    <span className="font-semibold text-green-600">✓ Included</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-700">Analytics</span>
                    <span className="font-semibold text-green-600">✓ Included</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-gray-700">Support</span>
                    <span className="font-semibold text-gray-900">Email</span>
                  </div>
                </div>
                <div className="text-center">
                  <div className="text-3xl font-bold text-gray-900 mb-2">$29</div>
                  <div className="text-gray-600">per month</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Job Seeker CTA Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-white">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-gray-900 mb-6">
            Ready to transform your job search?
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Try one <strong>FREE job search</strong> to see our AI in action, then upgrade to unlock unlimited searches and company names.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              onClick={() => navigate('/job-search')}
              size="lg"
              className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 text-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-300 transform hover:scale-105"
            >
              Try Free Job Search
              <ArrowRight className="ml-2 w-5 h-5" />
            </Button>
            <Button
              onClick={() => navigate('/subscribe?plan=job-seeker-premium')}
              variant="outline"
              size="lg"
              className="border-2 border-gray-300 text-gray-700 hover:border-blue-600 hover:text-blue-600 px-8 py-4 text-lg font-semibold transition-all duration-300"
            >
              View Premium Plans
            </Button>
          </div>
          <p className="text-sm text-gray-500 mt-4">
            No credit card required • 100% free trial
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer ref={footerRef} className="bg-gray-900 text-white py-16 px-4 sm:px-6 lg:px-8 opacity-0 translate-y-20 transition-all duration-1000 ease-out">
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

      <style>{`
        .animate-in {
          opacity: 1 !important;
          transform: translateY(0) !important;
        }
        
        .scroll-section {
          opacity: 0;
          transform: translateY(20px);
          transition: all 0.6s ease-out;
        }
        
        .stagger-animation > * {
          opacity: 0;
          transform: translateY(20px);
          transition: all 0.6s ease-out;
        }
        
        .stagger-animation.animate-in > *:nth-child(1) { transition-delay: 0.1s; }
        .stagger-animation.animate-in > *:nth-child(2) { transition-delay: 0.2s; }
        .stagger-animation.animate-in > *:nth-child(3) { transition-delay: 0.3s; }
        .stagger-animation.animate-in > *:nth-child(4) { transition-delay: 0.4s; }
        
        .stagger-animation.animate-in > * {
          opacity: 1;
          transform: translateY(0);
        }
      `}</style>
    </div>
  );
};

export default LandingPage; 