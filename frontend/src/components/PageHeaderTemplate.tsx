import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from './ui/button';
import { 
  Search, 
  ChevronDown,
  Building2,
  User
} from 'lucide-react';

interface PageHeaderTemplateProps {
  children?: React.ReactNode;
}

const PageHeaderTemplate: React.FC<PageHeaderTemplateProps> = ({ children }) => {
  const navigate = useNavigate();
  const [isPricingDropdownOpen, setIsPricingDropdownOpen] = useState(false);
  const pricingDropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (pricingDropdownRef.current && !pricingDropdownRef.current.contains(event.target as Node)) {
        setIsPricingDropdownOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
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
                onClick={() => navigate('/')}
                className="text-gray-600 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
              >
                Home
              </button>
              <button 
                onClick={() => navigate('/features')}
                className="text-gray-600 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
              >
                Features
              </button>
              
              {/* Pricing Dropdown */}
              <div className="relative" ref={pricingDropdownRef}>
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

      {/* Page Content */}
      {children}
    </div>
  );
};

export default PageHeaderTemplate; 