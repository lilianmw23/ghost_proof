import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { 
  Search, 
  MapPin, 
  Briefcase, 
  Building2, 
  Eye, 
  Lock,
  Star,
  Zap,
  Shield,
  AlertTriangle,
  Check,
  Bell,
  Filter,
  Bookmark,
  X,
  Sparkles,
  DollarSign,
  Clock,
  Calendar,
  Users,
  Globe
} from 'lucide-react';

interface Job {
  id: number;
  title: string;
  company: string;
  location: string;
  workSetting: string;
  salary: string;
  type: string;
  posted: string;
  earlyApplicant: boolean;
  description: string;
  requirements: string[];
  benefits: string[];
}

const JobSearchPage = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [location, setLocation] = useState('');
  const [workSetting, setWorkSetting] = useState('');
  const [salaryRange, setSalaryRange] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJob, setSelectedJob] = useState<Job | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [showSignupPrompt, setShowSignupPrompt] = useState(false);
  const [activeTab, setActiveTab] = useState('search');
  const [showFilters, setShowFilters] = useState(false);
  const [isCheckingAccess, setIsCheckingAccess] = useState(true);

  // Check if user has already searched (free users only get one search)
  useEffect(() => {
    checkSearchAccess();
  }, []);

  const generateDeviceId = () => {
    // Generate a device ID based on multiple factors
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    ctx?.fillText('JobFinder AI', 10, 10);
    const canvasFingerprint = canvas.toDataURL();
    
    const screenInfo = `${window.screen.width}x${window.screen.height}x${window.screen.colorDepth}`;
    const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    const language = navigator.language;
    
    // Create a hash of device characteristics
    const deviceString = `${canvasFingerprint}-${screenInfo}-${timezone}-${language}`;
    return btoa(deviceString).slice(0, 32);
  };

  const generateSessionId = () => {
    // Generate a session ID that persists during the browser session
    if (!sessionStorage.getItem('jobFinderSessionId')) {
      const sessionId = Math.random().toString(36).substring(2) + Date.now().toString(36);
      sessionStorage.setItem('jobFinderSessionId', sessionId);
    }
    return sessionStorage.getItem('jobFinderSessionId');
  };

  const checkSearchAccess = async () => {
    try {
      const email = localStorage.getItem('userEmail') || localStorage.getItem('trialEmail') || '';
      const token = localStorage.getItem('userToken') || localStorage.getItem('trialToken') || '';
      
      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };
      
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }
      
      const response = await fetch('http://localhost:8000/check-trial-status', {
        method: 'POST',
        headers,
      });
      
      const result = await response.json();
      
      if (!result.can_search) {
        setHasSearched(true);
        setShowSignupPrompt(true);
      }
      
      setIsCheckingAccess(false);
    } catch (error) {
      console.error('Error checking trial status:', error);
      setIsCheckingAccess(false);
      // Fallback to allowing search if we can't verify access
      setHasSearched(false);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Check if free user has already searched
    if (hasSearched) {
      setShowSignupPrompt(true);
      return;
    }
    
    setIsSearching(true);
    
    try {
      // Check trial status before allowing search
      const email = localStorage.getItem('userEmail') || localStorage.getItem('trialEmail') || '';
      const token = localStorage.getItem('userToken') || localStorage.getItem('trialToken') || '';
      
      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };
      
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }
      
      const trialCheckResponse = await fetch('http://localhost:8000/check-trial-status', {
        method: 'POST',
        headers,
      });
      
      const trialResult = await trialCheckResponse.json();
      
      if (!trialResult.can_search) {
        setHasSearched(true);
        setShowSignupPrompt(true);
        setIsSearching(false);
        return;
      }
      
      // If we get here, the search is allowed
      // Simulate API call
      setTimeout(() => {
        const mockJobs: Job[] = [
          {
            id: 1,
            title: "Senior Software QA Engineer (Remote)",
            company: "Fieldmaterials",
            location: "San Francisco (CA)",
            workSetting: "Remote",
            salary: "USD 100,000 - 130,000",
            type: "Full time",
            posted: "Today",
            earlyApplicant: true,
            description: "We are looking for a Senior QA Engineer to join our growing team. You will be responsible for ensuring the quality of our software products through comprehensive testing strategies.",
            requirements: [
              "5+ years of experience in software testing",
              "Experience with automated testing frameworks",
              "Strong understanding of QA methodologies",
              "Excellent communication skills"
            ],
            benefits: [
              "Competitive salary",
              "Health insurance",
              "401k matching",
              "Flexible work hours"
            ]
          },
          {
            id: 2,
            title: "QA Engineer (Transportation System sphere)",
            company: "Coherent Solutions, Inc.",
            location: "Georgia (VT)",
            workSetting: "Remote",
            salary: "USD 70,000 - 90,000",
            type: "Full time",
            posted: "Today",
            earlyApplicant: true,
            description: "Join our transportation technology team as a QA Engineer. Help us ensure the quality and reliability of critical transportation systems.",
            requirements: [
              "3+ years of QA experience",
              "Knowledge of transportation systems",
              "Experience with manual and automated testing",
              "Attention to detail"
            ],
            benefits: [
              "Health benefits",
              "Professional development",
              "Remote work options",
              "Team collaboration"
            ]
          },
          {
            id: 3,
            title: "Quality Assurance Lead (AI Focus)",
            company: "VIMO INC",
            location: "Mountain View, CA",
            workSetting: "Hybrid",
            salary: "USD 120,000 - 150,000",
            type: "Full time",
            posted: "2 days ago",
            earlyApplicant: false,
            description: "Lead our AI quality assurance efforts. You'll be responsible for testing AI-powered features and ensuring they meet our high standards.",
            requirements: [
              "7+ years of QA experience",
              "Experience with AI/ML testing",
              "Leadership skills",
              "Python programming knowledge"
            ],
            benefits: [
              "Competitive salary",
              "Stock options",
              "Health insurance",
              "Flexible PTO"
            ]
          }
        ];
        
        setJobs(mockJobs);
        setSelectedJob(mockJobs[0]);
        setHasSearched(true); // Mark that user has searched
        setIsSearching(false);
      }, 1000);
      
    } catch (error) {
      console.error('Error during search:', error);
      setIsSearching(false);
      // If there's an error, assume the search failed and show signup prompt
      setHasSearched(true);
      setShowSignupPrompt(true);
    }
  };

  const handleSignup = () => {
    navigate('/subscribe?plan=job-seeker-premium&price_id=price_1RwtJc2Ff9ohHHLPNrSS0DuX');
  };

  // Show loading while checking access
  if (isCheckingAccess) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Checking your access...</p>
        </div>
      </div>
    );
  }

  // If free user has already searched, show signup prompt
  if (hasSearched) {
    return (
      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <div className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <div className="flex items-center space-x-3">
                <button
                  onClick={() => navigate('/')}
                  className="flex items-center space-x-3 hover:opacity-80 transition-opacity"
                >
                  <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                    <Sparkles className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex flex-col">
                    <span className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                      JobFinder AI
                    </span>
                    <span className="text-xs text-gray-500 -mt-1">Powered by AI</span>
                  </div>
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Signup Required Section */}
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-20 text-center">
          <div className="bg-white rounded-2xl shadow-xl p-12 border border-gray-200">
            <div className="w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-8">
              <AlertTriangle className="w-12 h-12 text-blue-600" />
            </div>
            
            <h1 className="text-3xl font-bold text-gray-900 mb-4">
              Free Search Limit Reached
            </h1>
            
            <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
              You've used your free job search. To continue browsing jobs and unlocking company names, 
              please sign up for our Premium plan.
            </p>
            
            <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl p-6 mb-8 border border-blue-200">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">What You Get with Premium:</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-left">
                <div className="flex items-center space-x-3">
                  <Check className="w-5 h-5 text-green-600" />
                  <span>Unlimited job searches</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Eye className="w-5 h-5 text-green-600" />
                  <span>See company names</span>
                </div>
                <div className="flex items-center space-x-3">
                  <Star className="w-5 h-5 text-green-600" />
                  <span>AI job matching</span>
                </div>
                <div className="flex items-center space-x-3">
                  <Bell className="w-5 h-5 text-green-600" />
                  <span>Smart notifications</span>
                </div>
              </div>
            </div>
            
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                onClick={handleSignup}
                size="lg"
                className="bg-green-600 hover:bg-green-700 text-white px-8 py-4 text-lg"
              >
                <Shield className="w-5 h-5 mr-2" />
                Get Premium - $5.99/month
              </Button>
              <Button
                onClick={() => navigate('/')}
                variant="outline"
                size="lg"
                className="px-8 py-4 text-lg"
              >
                Back to Home
              </Button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 shadow-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <button
                onClick={() => navigate('/')}
                className="flex items-center space-x-3 hover:opacity-80 transition-opacity"
              >
                <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-xl flex items-center justify-center shadow-lg">
                  <Sparkles className="w-6 h-6 text-white" />
                </div>
                <div className="flex flex-col">
                  <span className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                    JobFinder AI
                  </span>
                  <span className="text-xs text-gray-500 -mt-1">Powered by AI</span>
                </div>
              </button>
            </div>
            
            <div className="flex items-center space-x-4">
              <Button
                variant="ghost"
                onClick={() => navigate('/job-seeker/login')}
                className="text-gray-700 hover:text-green-600"
              >
                Job Seeker Login
              </Button>
              <Button
                variant="ghost"
                onClick={() => navigate('/employer/login')}
                className="text-gray-700 hover:text-blue-600"
              >
                Employer Login
              </Button>
              <Button
                onClick={() => navigate('/pricing')}
                className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg hover:shadow-xl transition-all duration-200 transform hover:scale-105"
              >
                Post Jobs
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Start Your Job Search
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Enter a job title, location, or keyword to find your next opportunity
          </p>
        </div>

        {/* Search and Filter Section */}
        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
          {/* Tabs */}
          <div className="flex space-x-8 mb-6 border-b border-gray-200">
            <button
              onClick={() => setActiveTab('search')}
              className={`pb-4 px-2 font-medium text-sm transition-colors ${
                activeTab === 'search'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Search
            </button>
            <button
              onClick={() => setActiveTab('bookmarked')}
              className={`pb-4 px-2 font-medium text-sm transition-colors ${
                activeTab === 'bookmarked'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Bookmarked (0)
            </button>
            <button
              onClick={() => setActiveTab('applied')}
              className={`pb-4 px-2 font-medium text-sm transition-colors ${
                activeTab === 'applied'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Applied jobs (0)
            </button>
            <button
              onClick={() => setActiveTab('not-interested')}
              className={`pb-4 px-2 font-medium text-sm transition-colors ${
                activeTab === 'not-interested'
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Not interested (0)
            </button>
          </div>

          {/* Search Form */}
          <form onSubmit={handleSearch} className="space-y-4">
            {/* Trial Status Indicator */}
            {!hasSearched && (
              <div className="bg-gradient-to-r from-blue-50 to-purple-50 border border-blue-200 rounded-xl p-4 mb-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                      <Sparkles className="w-4 h-4 text-blue-600" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-blue-900">
                        Free Trial Active
                      </p>
                      <p className="text-xs text-blue-600">
                        You have 1 free job search remaining
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-xs text-blue-600">
                      After this search, upgrade to continue
                    </p>
                  </div>
                </div>
              </div>
            )}
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
              <div className="lg:col-span-2">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Job title or keyword
                </label>
                <div className="relative">
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="e.g., qa engineer"
                    className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
                  />
                  {searchQuery && (
                    <button
                      type="button"
                      onClick={() => setSearchQuery('')}
                      className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  )}
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Location or zip code
                </label>
                <div className="relative">
                  <input
                    type="text"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    placeholder="e.g., remote"
                    className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
                  />
                  <Globe className="absolute right-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Work setting
                </label>
                <select
                  value={workSetting}
                  onChange={(e) => setWorkSetting(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
                >
                  <option value="">Any</option>
                  <option value="remote">Remote</option>
                  <option value="hybrid">Hybrid</option>
                  <option value="onsite">On-site</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Salary range
                </label>
                <select
                  value={salaryRange}
                  onChange={(e) => setSalaryRange(e.target.value)}
                  className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
                >
                  <option value="">Any</option>
                  <option value="40k-60k">USD 40,000 - 60,000</option>
                  <option value="60k-80k">USD 60,000 - 80,000</option>
                  <option value="80k-100k">USD 80,000 - 100,000</option>
                  <option value="100k-150k">USD 100,000 - 150,000</option>
                  <option value="150k+">USD 150,000+</option>
                </select>
              </div>
            </div>
            
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <Button
                  type="submit"
                  disabled={isSearching}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-xl font-medium transition-all duration-200 transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
                >
                  {isSearching ? (
                    <div className="flex items-center">
                      <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                      Searching...
                    </div>
                  ) : (
                    <div className="flex items-center">
                      <Search className="w-5 h-5 mr-2" />
                      Search Jobs
                    </div>
                  )}
                </Button>
                
                <Button
                  type="button"
                  onClick={() => setShowFilters(!showFilters)}
                  variant="outline"
                  className="border-gray-300 text-gray-700 hover:border-blue-600 hover:text-blue-600 px-6 py-3 rounded-xl transition-all duration-200"
                >
                  <Filter className="w-5 h-5 mr-2" />
                  Filters
                  {showFilters && <span className="ml-2 bg-blue-600 text-white text-xs px-2 py-1 rounded-full">1</span>}
                </Button>
              </div>
              
              <div className="flex items-center space-x-4">
                <span className="text-sm text-gray-600">
                  {jobs.length > 0 ? `${jobs.length} results` : 'No results yet'}
                </span>
                <Button
                  type="button"
                  variant="ghost"
                  className="text-blue-600 hover:text-blue-700 hover:bg-blue-50 px-4 py-2 rounded-lg transition-all duration-200"
                >
                  Save search
                </Button>
              </div>
            </div>
          </form>
        </div>

        {/* Results Section */}
        {jobs.length > 0 && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Job Listings */}
            <div className="lg:col-span-1 space-y-4">
              {jobs.map((job) => (
                <div
                  key={job.id}
                  onClick={() => setSelectedJob(job)}
                  className={`bg-white rounded-2xl p-6 cursor-pointer transition-all duration-200 hover:shadow-lg ${
                    selectedJob?.id === job.id
                      ? 'ring-2 ring-blue-500 shadow-lg'
                      : 'shadow-md hover:shadow-lg'
                  }`}
                >
                  <div className="flex justify-between items-start mb-3">
                    <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">
                      {job.title}
                    </h3>
                    <div className="flex space-x-2">
                      <button className="p-2 text-gray-400 hover:text-blue-600 transition-colors">
                        <Bookmark className="w-5 h-5" />
                      </button>
                      <button className="p-2 text-gray-400 hover:text-red-600 transition-colors">
                        <X className="w-5 h-5" />
                      </button>
                    </div>
                  </div>
                  
                  <p className="text-gray-600 font-medium mb-3">{job.company}</p>
                  
                  <div className="flex flex-wrap gap-2 mb-3">
                    <span className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full">
                      {job.location}
                    </span>
                    <span className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full">
                      {job.workSetting}
                    </span>
                    <span className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full">
                      {job.salary}
                    </span>
                    <span className="px-3 py-1 bg-gray-100 text-gray-700 text-sm rounded-full">
                      {job.type}
                    </span>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-500">{job.posted}</span>
                    {job.earlyApplicant && (
                      <span className="inline-flex items-center px-3 py-1 bg-green-100 text-green-800 text-sm rounded-full">
                        <Clock className="w-4 h-4 mr-1" />
                        Be an early applicant
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>

            {/* Job Details */}
            {selectedJob && (
              <div className="lg:col-span-2 bg-white rounded-2xl shadow-lg p-8">
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <h1 className="text-3xl font-bold text-gray-900 mb-2">
                      {selectedJob.title}
                    </h1>
                    <p className="text-xl text-gray-600 font-medium mb-4">
                      {selectedJob.company}
                    </p>
                  </div>
                  
                  <div className="flex space-x-3">
                    <button className="p-3 text-gray-400 hover:text-blue-600 transition-colors">
                      <Bookmark className="w-6 h-6" />
                    </button>
                    <button className="p-3 text-gray-400 hover:text-red-600 transition-colors">
                      <X className="w-6 h-6" />
                    </button>
                    <Button className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-xl font-medium transition-all duration-200 transform hover:scale-105">
                      Apply now
                    </Button>
                  </div>
                </div>
                
                <div className="flex flex-wrap gap-3 mb-6">
                  <span className="px-4 py-2 bg-gray-100 text-gray-700 rounded-full">
                    {selectedJob.location}
                  </span>
                  <span className="px-4 py-2 bg-gray-100 text-gray-700 rounded-full">
                    {selectedJob.workSetting}
                  </span>
                  <span className="px-4 py-2 bg-gray-100 text-gray-700 rounded-full">
                    {selectedJob.salary}
                  </span>
                  <span className="px-4 py-2 bg-gray-100 text-gray-700 rounded-full">
                    {selectedJob.type}
                  </span>
                </div>
                
                <div className="flex items-center justify-between mb-6">
                  <span className="text-gray-500">{selectedJob.posted}</span>
                  {selectedJob.earlyApplicant && (
                    <span className="inline-flex items-center px-4 py-2 bg-green-100 text-green-800 rounded-full">
                      <Clock className="w-4 h-4 mr-2" />
                      Be an early applicant
                    </span>
                  )}
                </div>
                
                {/* Resume Generation CTA */}
                <div className="bg-gradient-to-r from-purple-50 to-blue-50 border border-purple-200 rounded-2xl p-6 mb-8">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-blue-500 rounded-xl flex items-center justify-center mr-4">
                        <Zap className="w-6 h-6 text-white" />
                      </div>
                      <div>
                        <h3 className="text-lg font-semibold text-gray-900 mb-1">
                          Generate a tailored resume in minutes
                        </h3>
                        <p className="text-gray-600">
                          Land an interview and earn more. Learn more
                        </p>
                      </div>
                    </div>
                    <Button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-xl font-medium transition-all duration-200">
                      Generate a resume
                    </Button>
                  </div>
                </div>
                
                {/* Job Summary */}
                <div className="mb-8">
                  <h2 className="text-2xl font-bold text-gray-900 mb-4">Job summary</h2>
                  <p className="text-gray-700 leading-relaxed mb-6">
                    {selectedJob.description}
                  </p>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-3">Requirements</h3>
                      <ul className="space-y-2">
                        {selectedJob.requirements.map((req, index) => (
                          <li key={index} className="flex items-start">
                            <Check className="w-5 h-5 text-green-500 mr-3 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{req}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900 mb-3">Benefits</h3>
                      <ul className="space-y-2">
                        {selectedJob.benefits.map((benefit, index) => (
                          <li key={index} className="flex items-start">
                            <Star className="w-5 h-5 text-yellow-500 mr-3 mt-0.5 flex-shrink-0" />
                            <span className="text-gray-700">{benefit}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
                
                {/* Apply Button */}
                <div className="text-center">
                  <Button className="bg-blue-600 hover:bg-blue-700 text-white px-12 py-4 text-lg font-semibold rounded-2xl transition-all duration-200 transform hover:scale-105">
                    Apply for this position
                  </Button>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Empty State */}
        {jobs.length === 0 && !isSearching && (
          <div className="text-center py-20">
            <div className="w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-6">
              <Search className="w-12 h-12 text-gray-400" />
            </div>
            <h3 className="text-2xl font-semibold text-gray-900 mb-2">
              No jobs found yet
            </h3>
            <p className="text-gray-600 mb-8 max-w-md mx-auto">
              Try adjusting your search criteria or browse our featured opportunities
            </p>
          </div>
        )}

        {/* Trial Upgrade Prompt Modal */}
        {showSignupPrompt && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
            <div className="bg-white rounded-2xl p-8 max-w-md w-full text-center">
              <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center mx-auto mb-6">
                <Lock className="w-8 h-8 text-white" />
              </div>
              
              <h3 className="text-2xl font-bold text-gray-900 mb-4">
                Free Trial Exhausted
              </h3>
              
              <p className="text-gray-600 mb-6">
                You've used your one free job search. Upgrade to premium to unlock unlimited searches, company names, and AI-powered job matching.
              </p>
              
              <div className="space-y-3 mb-6">
                <div className="flex items-center justify-center space-x-2">
                  <Check className="w-5 h-5 text-green-500" />
                  <span className="text-sm text-gray-600">Unlimited job searches</span>
                </div>
                <div className="flex items-center justify-center space-x-2">
                  <Check className="w-5 h-5 text-green-500" />
                  <span className="text-sm text-gray-600">See company names</span>
                </div>
                <div className="flex items-center justify-center space-x-2">
                  <Check className="w-5 h-5 text-green-500" />
                  <span className="text-sm text-gray-600">AI-powered matching</span>
                </div>
              </div>
              
              <div className="flex flex-col sm:flex-row gap-3">
                <Button
                  onClick={() => navigate('/subscribe?plan=job-seeker-premium')}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-xl font-medium transition-all duration-200"
                >
                  Upgrade to Premium
                </Button>
                
                <Button
                  onClick={() => setShowSignupPrompt(false)}
                  variant="outline"
                  className="border-gray-300 text-gray-700 hover:border-gray-400 px-6 py-3 rounded-xl font-medium transition-all duration-200"
                >
                  Maybe Later
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default JobSearchPage; 