import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { 
  Search, 
  Shield, 
  FileText, 
  Users, 
  Lock, 
  CheckCircle,
  Eye,
  Database,
  Globe,
  ArrowRight,
  Sparkles,
  Info,
  AlertTriangle
} from 'lucide-react';

const PrivacyPolicyPage = () => {
  const navigate = useNavigate();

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
              <button 
                onClick={() => navigate('/subscribe')}
                className="text-gray-600 hover:text-gray-900 transition-colors bg-transparent border-none cursor-pointer"
              >
                Pricing
              </button>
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
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gradient-to-br from-green-50 via-emerald-50 to-teal-50">
        <div className="max-w-4xl mx-auto text-center">
          <div className="w-20 h-20 bg-gradient-to-br from-green-600 to-emerald-600 rounded-2xl flex items-center justify-center mx-auto mb-6 shadow-lg">
            <Shield className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Privacy Policy
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto leading-relaxed">
            Your privacy is our priority. Learn how we protect your personal information 
            and ensure your data remains secure and confidential.
          </p>
          <div className="flex items-center justify-center space-x-6 mt-8 text-sm text-gray-500">
            <div className="flex items-center space-x-2">
              <CheckCircle className="w-4 h-4 text-green-500" />
              <span>Last updated: January 2025</span>
            </div>
            <div className="flex items-center space-x-2">
              <Lock className="w-4 h-4 text-emerald-500" />
              <span>GDPR compliant</span>
            </div>
          </div>
        </div>
      </section>

      {/* Quick Navigation */}
      <section className="py-12 px-4 sm:px-6 lg:px-8 bg-white border-b border-gray-100">
        <div className="max-w-6xl mx-auto">
          <div className="flex flex-wrap justify-center gap-4">
            <button 
              onClick={() => document.getElementById('data-collection')?.scrollIntoView({ behavior: 'smooth' })}
              className="px-6 py-3 bg-green-100 text-green-700 rounded-full hover:bg-green-200 transition-colors font-medium"
            >
              Data Collection
            </button>
            <button 
              onClick={() => document.getElementById('data-usage')?.scrollIntoView({ behavior: 'smooth' })}
              className="px-6 py-3 bg-blue-100 text-blue-700 rounded-full hover:bg-blue-200 transition-colors font-medium"
            >
              Data Usage
            </button>
            <button 
              onClick={() => document.getElementById('data-protection')?.scrollIntoView({ behavior: 'smooth' })}
              className="px-6 py-3 bg-purple-100 text-purple-700 rounded-full hover:bg-purple-200 transition-colors font-medium"
            >
              Data Protection
            </button>
            <button 
              onClick={() => document.getElementById('user-rights')?.scrollIntoView({ behavior: 'smooth' })}
              className="px-6 py-3 bg-orange-100 text-orange-700 rounded-full hover:bg-orange-200 transition-colors font-medium"
            >
              Your Rights
            </button>
            <button 
              onClick={() => document.getElementById('cookies')?.scrollIntoView({ behavior: 'smooth' })}
              className="px-6 py-3 bg-red-100 text-red-700 rounded-full hover:bg-red-200 transition-colors font-medium"
            >
              Cookies
            </button>
          </div>
        </div>
      </section>

      {/* Main Content */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          
          {/* Data Collection */}
          <div id="data-collection" className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-green-500 to-emerald-600 rounded-xl flex items-center justify-center">
                <Database className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">Data Collection</h2>
            </div>
            <div className="bg-gradient-to-r from-green-50 to-emerald-50 border-l-4 border-green-500 p-6 rounded-r-lg">
              <p className="text-lg text-gray-700 leading-relaxed mb-4">
                We collect information that you provide directly to us, such as when you create an account, 
                submit a job application, or contact our support team.
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                <div className="bg-white rounded-lg p-4 border border-green-200">
                  <h4 className="font-semibold text-gray-900 mb-2">Personal Information</h4>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>• Name and contact details</li>
                    <li>• Professional experience</li>
                    <li>• Resume and cover letters</li>
                    <li>• Job preferences</li>
                  </ul>
                </div>
                <div className="bg-white rounded-lg p-4 border border-green-200">
                  <h4 className="font-semibold text-gray-900 mb-2">Usage Data</h4>
                  <ul className="text-sm text-gray-600 space-y-1">
                    <li>• Search queries and filters</li>
                    <li>• Job applications submitted</li>
                    <li>• Platform interactions</li>
                    <li>• Device information</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>

          {/* Data Usage */}
          <div id="data-usage" className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center">
                <Eye className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">How We Use Your Data</h2>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow">
                <div className="flex items-center space-x-3 mb-4">
                  <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                    <Search className="w-4 h-4 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">Job Matching</h3>
                </div>
                <p className="text-gray-600">
                  We use your profile information and preferences to provide personalized 
                  job recommendations and improve our AI matching algorithms.
                </p>
              </div>
              <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow">
                <div className="flex items-center space-x-3 mb-4">
                  <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center">
                    <Shield className="w-4 h-4 text-purple-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">Platform Security</h3>
                </div>
                <p className="text-gray-600">
                  Your data helps us maintain platform security, prevent fraud, 
                  and ensure compliance with our terms of service.
                </p>
              </div>
            </div>
          </div>

          {/* Data Protection */}
          <div id="data-protection" className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-600 rounded-xl flex items-center justify-center">
                <Lock className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">Data Protection & Security</h2>
            </div>
            <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
              <div className="space-y-6">
                <div className="flex items-start space-x-3">
                  <CheckCircle className="w-5 h-5 text-green-500 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">Encryption</h4>
                    <p className="text-gray-600">All data is encrypted using industry-standard AES-256 encryption both in transit and at rest.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <CheckCircle className="w-5 h-5 text-green-500 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">Access Controls</h4>
                    <p className="text-gray-600">Strict access controls ensure only authorized personnel can access your personal information.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <CheckCircle className="w-5 h-5 text-green-500 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">Regular Audits</h4>
                    <p className="text-gray-600">We conduct regular security audits and penetration testing to identify and fix vulnerabilities.</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <CheckCircle className="w-5 h-5 text-green-500 mt-1 flex-shrink-0" />
                  <div>
                    <h4 className="font-semibold text-gray-900">GDPR Compliance</h4>
                    <p className="text-gray-600">We fully comply with GDPR requirements and respect your data protection rights.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* User Rights */}
          <div id="user-rights" className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-indigo-500 to-blue-600 rounded-xl flex items-center justify-center">
                <Users className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">Your Data Rights</h2>
            </div>
            <div className="bg-gradient-to-r from-indigo-50 to-blue-50 border-l-4 border-indigo-500 p-6 rounded-r-lg">
              <div className="space-y-4">
                <p className="text-lg text-gray-700 leading-relaxed">
                  Under GDPR and other privacy regulations, you have several rights regarding your personal data:
                </p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
                  <div className="bg-white rounded-lg p-4 border border-indigo-200">
                    <h4 className="font-semibold text-gray-900 mb-2">Access & Portability</h4>
                    <p className="text-sm text-gray-600">Request a copy of your data or transfer it to another service.</p>
                  </div>
                  <div className="bg-white rounded-lg p-4 border border-indigo-200">
                    <h4 className="font-semibold text-gray-900 mb-2">Correction & Updates</h4>
                    <p className="text-sm text-gray-600">Update or correct inaccurate information in your profile.</p>
                  </div>
                  <div className="bg-white rounded-lg p-4 border border-indigo-200">
                    <h4 className="font-semibold text-gray-900 mb-2">Deletion</h4>
                    <p className="text-sm text-gray-600">Request complete deletion of your account and personal data.</p>
                  </div>
                  <div className="bg-white rounded-lg p-4 border border-indigo-200">
                    <h4 className="font-semibold text-gray-900 mb-2">Objection</h4>
                    <p className="text-sm text-gray-600">Object to certain types of data processing.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Cookies */}
          <div id="cookies" className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-orange-500 to-red-600 rounded-xl flex items-center justify-center">
                <Globe className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">Cookies & Tracking</h2>
            </div>
            <div className="bg-gradient-to-r from-orange-50 to-red-50 border-l-4 border-orange-500 p-6 rounded-r-lg">
              <div className="space-y-4">
                <p className="text-lg text-gray-700 leading-relaxed">
                  We use cookies and similar technologies to enhance your experience and provide essential functionality:
                </p>
                <div className="space-y-3">
                  <div className="flex items-start space-x-2">
                    <span className="text-orange-500 font-bold">•</span>
                    <span className="text-gray-700"><strong>Essential Cookies:</strong> Required for basic platform functionality</span>
                  </div>
                  <div className="flex items-start space-x-2">
                    <span className="text-orange-500 font-bold">•</span>
                    <span className="text-gray-700"><strong>Analytics Cookies:</strong> Help us improve our services</span>
                  </div>
                  <div className="flex items-start space-x-2">
                    <span className="text-orange-500 font-bold">•</span>
                    <span className="text-gray-700"><strong>Preference Cookies:</strong> Remember your settings and preferences</span>
                  </div>
                  <div className="flex items-start space-x-2">
                    <span className="text-orange-500 font-bold">•</span>
                    <span className="text-gray-700"><strong>Marketing Cookies:</strong> Provide relevant job recommendations</span>
                  </div>
                </div>
                <div className="mt-4 p-4 bg-white/50 rounded-lg">
                  <p className="text-sm text-gray-600">
                    <strong>Cookie Control:</strong> You can manage your cookie preferences through your browser settings 
                    or our cookie consent manager.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Third Party Services */}
          <div className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-teal-500 to-green-600 rounded-xl flex items-center justify-center">
                <Info className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">Third-Party Services</h2>
            </div>
            <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
              <p className="text-gray-700 mb-4">
                We may use third-party services for specific functionality. These services have their own privacy policies:
              </p>
              <div className="space-y-3 text-gray-600">
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-4 h-4 text-green-500" />
                  <span><strong>Stripe:</strong> Secure payment processing</span>
                </div>
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-4 h-4 text-green-500" />
                  <span><strong>OpenAI:</strong> AI-powered job matching</span>
                </div>
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-4 h-4 text-green-500" />
                  <span><strong>Google Analytics:</strong> Platform performance insights</span>
                </div>
              </div>
            </div>
          </div>

          {/* Contact Information */}
          <div className="mb-16">
            <div className="flex items-center space-x-4 mb-6">
              <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
                <AlertTriangle className="w-6 h-6 text-white" />
              </div>
              <h2 className="text-3xl font-bold text-gray-900">Contact Our Privacy Team</h2>
            </div>
            <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm">
              <p className="text-gray-700 mb-4">
                If you have questions about this Privacy Policy or need to exercise your data rights:
              </p>
              <div className="space-y-2 text-gray-600">
                <p><strong>Privacy Officer:</strong> privacy@jobfinderai.com</p>
                <p><strong>Data Protection:</strong> dpo@jobfinderai.com</p>
                <p><strong>General Support:</strong> support@jobfinderai.com</p>
                <p><strong>Address:</strong> 123 AI Street, Tech City, TC 12345</p>
              </div>
            </div>
          </div>

          {/* CTA Section */}
          <div className="text-center py-12 bg-gradient-to-r from-green-50 to-emerald-50 rounded-2xl">
            <h3 className="text-2xl font-bold text-gray-900 mb-4">
              Your privacy matters to us
            </h3>
            <p className="text-gray-600 mb-6">
              Join thousands of users who trust us with their personal information
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button
                onClick={() => navigate('/job-search')}
                size="lg"
                className="bg-green-600 hover:bg-green-700 text-white px-8 py-4 text-lg font-semibold shadow-lg hover:shadow-xl transition-all duration-300"
              >
                Try Free Job Search
                <ArrowRight className="ml-2 w-5 h-5" />
              </Button>
              <Button
                onClick={() => navigate('/subscribe')}
                size="lg"
                variant="outline"
                className="border-2 border-green-600 text-green-600 hover:bg-green-600 hover:text-white px-8 py-4 text-lg font-semibold transition-all duration-300"
              >
                View Plans
              </Button>
            </div>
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
                <li><button onClick={() => navigate('/')} className="hover:text-white transition-colors bg-transparent border-none cursor-pointer text-left">Home</button></li>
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

export default PrivacyPolicyPage; 