import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { 
  CheckCircle, 
  Shield,
  ArrowRight,
  Building2,
  Sparkles,
  Clock
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';

interface PaymentSuccessData {
  session_id: string;
  plan: string;
  plan_name: string;
  amount: number;
  customer_email: string;
  verified: boolean;
}

const PaymentSuccessPage = () => {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [searchParams] = useSearchParams();
  const [paymentData, setPaymentData] = useState<PaymentSuccessData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [verificationError, setVerificationError] = useState<string | null>(null);
  const [isAuthenticating, setIsAuthenticating] = useState(false);

  useEffect(() => {
    const sessionId = searchParams.get('session_id');
    const plan = searchParams.get('plan');
    
    if (sessionId && plan) {
      // Verify the payment with the backend
      verifyPayment(sessionId, plan);
    } else {
      setVerificationError('Missing payment session information');
      setIsLoading(false);
    }
  }, [searchParams]);

  const verifyPayment = async (sessionId: string, plan: string) => {
    try {
      // In a real app, you'd verify the payment with your backend
      // For now, we'll simulate the verification
      const planName = plan === 'basic' ? 'Basic Plan' : plan === 'premium' ? 'Premium Plan' : 'Enterprise Plan';
      const amount = plan === 'basic' ? 29.99 : plan === 'premium' ? 99.99 : 299.99;
      
      // Simulate API call delay
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setPaymentData({
        session_id: sessionId,
        plan: plan,
        plan_name: planName,
        amount: amount,
        customer_email: 'customer@example.com', // This would come from the session
        verified: true
      });
      
      setIsLoading(false);
      
      // Automatically authenticate the user after successful payment verification
      await authenticateUser(sessionId);
      
    } catch (error) {
      console.error('Payment verification failed:', error);
      setVerificationError('Payment verification failed. Please contact support.');
      setIsLoading(false);
    }
  };

  const authenticateUser = async (sessionId: string) => {
    setIsAuthenticating(true);
    try {
      // Get the employer details from the session metadata
      // In a real app, you'd get this from your backend
      const employerEmail = searchParams.get('customer_email') || 'employer@example.com';
      
      // Attempt to log in the employer
      const loginResponse = await axios.post('http://localhost:8000/employer/login', {
        email: employerEmail,
        password: 'temporary_password' // In production, you'd handle this differently
      });

      if (loginResponse.data.success) {
        // Use the auth context to log in as employer
        const { token, employer } = loginResponse.data;
        login(token, employer, 'employer');
        console.log('Employer automatically authenticated:', employer);
      } else {
        // If login fails, try to create a temporary session
        console.log('Auto-login failed, creating temporary session');
        localStorage.setItem('tempSessionId', sessionId);
        localStorage.setItem('isTempAuthenticated', 'true');
      }
    } catch (error) {
      console.error('Authentication error:', error);
      // Create a temporary session anyway
      localStorage.setItem('tempSessionId', sessionId);
      localStorage.setItem('isTempAuthenticated', 'true');
    } finally {
      setIsAuthenticating(false);
    }
  };

  const handleContinueToDashboard = () => {
    navigate('/employer/dashboard');
  };

  const handlePostJob = () => {
    navigate('/post-job');
  };

  const handleViewJobs = () => {
    navigate('/job-search');
  };

  if (isLoading || isAuthenticating) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">
            {isLoading ? 'Verifying your payment...' : 'Setting up your account...'}
          </p>
        </div>
      </div>
    );
  }

  if (!paymentData && !verificationError) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Shield className="w-8 h-8 text-red-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Payment Verification Failed</h2>
          <p className="text-gray-600 mb-6">Unable to verify your payment. Please contact support.</p>
          <Button onClick={() => navigate('/subscribe?plan=basic')}>
            Try Again
          </Button>
        </div>
      </div>
    );
  }

  if (verificationError) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Shield className="w-8 h-8 text-red-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Payment Verification Failed</h2>
          <p className="text-gray-600 mb-6">{verificationError}</p>
          <Button onClick={() => navigate('/subscribe?plan=basic')}>
            Try Again
          </Button>
        </div>
      </div>
    );
  }

  // At this point, paymentData should be guaranteed to exist
  if (!paymentData) {
    return null; // This should never happen, but TypeScript needs it
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <button
                onClick={() => navigate('/')}
                className="flex items-center space-x-3 hover:opacity-80 transition-opacity"
              >
                <Shield className="w-8 h-8 text-blue-600" />
                <span className="text-xl font-bold text-gray-900">JobFinder AI</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Success Content */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="text-center mb-12">
          {/* Success Icon */}
          <div className="w-24 h-24 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-6">
            <CheckCircle className="w-12 h-12 text-green-600" />
          </div>
          
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Payment Successful!
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Welcome to JobFinder AI! Your subscription is now active.
          </p>
        </div>

        {/* Payment Details Card */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-8 mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">
            Payment Confirmation
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-4">
              <div className="flex justify-between">
                <span className="text-gray-600">Plan:</span>
                <span className="font-semibold text-gray-900">{paymentData.plan_name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Amount:</span>
                <span className="font-semibold text-gray-900">${paymentData.amount}/month</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Status:</span>
                <span className="font-semibold text-green-600">Active</span>
              </div>
            </div>
            
            <div className="space-y-4">
              <div className="flex justify-between">
                <span className="text-gray-600">Session ID:</span>
                <span className="font-mono text-sm text-gray-500">{paymentData.session_id.slice(0, 8)}...</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Email:</span>
                <span className="font-semibold text-gray-900">{paymentData.customer_email}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Date:</span>
                <span className="font-semibold text-gray-900">{new Date().toLocaleDateString()}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Next Steps */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-8 mb-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-6 text-center">
            What's Next?
          </h3>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Building2 className="w-8 h-8 text-blue-600" />
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">Post Your First Job</h4>
              <p className="text-sm text-gray-600">
                Create a detailed job posting to attract qualified candidates
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Sparkles className="w-8 h-8 text-purple-600" />
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">AI Verification</h4>
              <p className="text-sm text-gray-600">
                Our AI will automatically verify and optimize your job posting
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Clock className="w-8 h-8 text-green-600" />
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">Start Hiring</h4>
              <p className="text-sm text-gray-600">
                Review applications and connect with potential candidates
              </p>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button
            onClick={handlePostJob}
            size="lg"
            className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 text-lg"
          >
            Post Your First Job
            <ArrowRight className="ml-2 w-5 h-5" />
          </Button>
          
          <Button
            onClick={handleViewJobs}
            variant="outline"
            size="lg"
            className="border-2 border-gray-300 text-gray-700 hover:border-blue-600 hover:text-blue-600 px-8 py-3 text-lg"
          >
            Browse Existing Jobs
          </Button>
        </div>

        {/* Additional Info */}
        <div className="mt-12 text-center">
          <div className="bg-blue-50 rounded-lg p-6 max-w-2xl mx-auto">
            <h4 className="font-semibold text-blue-900 mb-2">
              Need Help Getting Started?
            </h4>
            <p className="text-blue-700 text-sm mb-4">
              Our team is here to help you make the most of JobFinder AI. 
              Check out our getting started guide or contact support.
            </p>
            <div className="flex flex-col sm:flex-row gap-3 justify-center">
              <Button variant="outline" size="sm" className="border-blue-300 text-blue-700 hover:bg-blue-50">
                View Guide
              </Button>
              <Button variant="outline" size="sm" className="border-blue-300 text-blue-700 hover:bg-blue-50">
                Contact Support
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PaymentSuccessPage; 