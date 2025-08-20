import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { 
  Shield, 
  Lock,
  Check,
  ArrowRight,
  CreditCard,
  Loader2,
  Sparkles
} from 'lucide-react';

interface PricingPlan {
  name: string;
  description: string;
  price: number;
  period: string;
  features: string[];
  stripePriceId?: string;
}

interface FormData {
  email: string;
  password: string;
  confirm_password: string;
}

const SubscribePage = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const planType = searchParams.get('plan') || 'basic';
  const [formData, setFormData] = useState<FormData>({
    email: '',
    password: '',
    confirm_password: ''
  });
  const [passwordStrength, setPasswordStrength] = useState<string>('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string>('');

  const plans: Record<string, PricingPlan> = {
    basic: {
      name: "Basic Plan",
      description: "Perfect for small businesses and startups",
      price: 29.99,
      period: "month",
      stripePriceId: "price_1Rw9E82Ff9ohHHLP7DHO8Ixs", // Real Stripe price ID
      features: [
        "Up to 3 job postings per month",
        "Basic job verification",
        "Standard support",
        "Email notifications"
      ]
    },
    premium: {
      name: "Premium Plan",
      description: "Advanced features including AI candidate vetting",
      price: 99.99,
      period: "month",
      stripePriceId: "price_1Rw9Eu2Ff9ohHHLPnggk8O9X", // Real Stripe price ID
      features: [
        "Up to 10 job postings per month",
        "Advanced AI job verification",
        "Priority support",
        "Analytics dashboard",
        "Custom branding",
        "API access"
      ]
    },
    "job-seeker-premium": {
      name: "Job Seeker Premium",
      description: "Unlock company names and get AI-powered job matching",
      price: 5.99,
      period: "month",
      stripePriceId: "price_1RwtJc2Ff9ohHHLPNrSS0DuX", // Real Stripe price ID for job seekers
      features: [
        "Unlimited job searches",
        "See company names for all jobs",
        "AI-powered job matching",
        "Smart job notifications",
        "AI resume optimization",
        "Data privacy protection",
        "Advanced job filters",
        "Mobile app access"
      ]
    },
    enterprise: {
      name: "Enterprise Plan",
      description: "Custom solutions for large organizations",
      price: 299.99,
      period: "month",
      stripePriceId: "enterprise_custom", // You'll need to create this in Stripe
      features: [
        "Unlimited job postings",
        "White-label solution",
        "Dedicated account manager",
        "Custom integrations",
        "SLA guarantees",
        "On-premise deployment"
      ]
    }
  };

  const selectedPlan = plans[planType] || plans.basic;

  useEffect(() => {
    // Validate password strength
    const password = formData.password;
    if (password.length === 0) {
      setPasswordStrength('');
    } else if (password.length < 8) {
      setPasswordStrength('weak');
    } else if (password.length < 12) {
      setPasswordStrength('medium');
    } else {
      setPasswordStrength('strong');
    }
  }, [formData.password]);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setError(''); // Clear error when user types
  };

  const validateForm = (): boolean => {
    if (!formData.email || !formData.password || !formData.confirm_password) {
      setError('All fields are required');
      return false;
    }

    if (formData.password !== formData.confirm_password) {
      setError('Passwords do not match');
      return false;
    }

    if (formData.password.length < 8) {
      setError('Password must be at least 8 characters long');
      return false;
    }

    if (passwordStrength === 'weak') {
      setError('Please choose a stronger password');
      return false;
    }

    return true;
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setIsProcessing(true);
    setError('');

    try {
      let userData;
      
      // Handle different plan types
      if (planType === 'job-seeker-premium') {
        // For job seekers, we'll create a different type of account
        // This would need to be implemented in the backend
        const userResponse = await fetch('http://localhost:8000/job-seeker/register', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            email: formData.email,
            password: formData.password,
            subscription_tier: 'premium'
          }),
        });

        if (!userResponse.ok) {
          const errorData = await userResponse.json();
          throw new Error(errorData.detail || 'Failed to create job seeker account');
        }

        userData = await userResponse.json();
      } else {
        // For employers, use the existing logic
        const userResponse = await fetch('http://localhost:8000/employer/register', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            email: formData.email,
            password: formData.password,
            company_name: 'Company Name', // You might want to add this field
            contact_name: 'Contact Name', // You might want to add this field
            subscription_tier: planType
          }),
        });

        if (!userResponse.ok) {
          const errorData = await userResponse.json();
          throw new Error(errorData.detail || 'Failed to create account');
        }

        userData = await userResponse.json();
      }
      
      // Now create Stripe checkout session
      const checkoutResponse = await fetch('http://localhost:8000/create-checkout-session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          price_id: selectedPlan.stripePriceId,
          success_url: `${window.location.origin}/payment-success?plan=${planType}&session_id={CHECKOUT_SESSION_ID}`,
          cancel_url: `${window.location.origin}/subscribe?plan=${planType}`,
          customer_email: formData.email,
          metadata: {
            plan_type: planType,
            user_id: userData.employer_id || userData.user_id,
            plan_name: selectedPlan.name,
            employer_id: userData.employer_id,
            user_type: planType === 'job-seeker-premium' ? 'job-seeker' : 'employer',
            subscription_plan: planType === 'job-seeker-premium' ? 'premium' : planType
          }
        }),
      });

      if (!checkoutResponse.ok) {
        const errorData = await checkoutResponse.json();
        throw new Error(errorData.detail || 'Failed to create checkout session');
      }

      const checkoutData = await checkoutResponse.json();
      
      // Redirect to Stripe Checkout
      if (checkoutData.url) {
        window.location.href = checkoutData.url;
      } else {
        throw new Error('No checkout URL received');
      }

    } catch (error: any) {
      console.error('Payment error:', error);
      setError(error.message || 'Something went wrong. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };

  const getPasswordStrengthColor = () => {
    switch (passwordStrength) {
      case 'weak': return 'text-red-600';
      case 'medium': return 'text-yellow-600';
      case 'strong': return 'text-green-600';
      default: return 'text-gray-400';
    }
  };

  const getPasswordStrengthText = () => {
    switch (passwordStrength) {
      case 'weak': return 'Weak';
      case 'medium': return 'Medium';
      case 'strong': return 'Strong';
      default: return '';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-gray-100 sticky top-0 z-50">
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
              {/* Back to Home button removed */}
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
          
          {/* Left Column - Account Creation */}
          <div>
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              <h1 className="text-3xl font-bold text-gray-900 mb-2">
                {planType === 'job-seeker-premium' ? 'Create Your Job Seeker Account' : 'Create Your Employer Account'}
              </h1>
              <p className="text-gray-600 mb-8">
                {planType === 'job-seeker-premium' 
                  ? 'Set up your JobFinder AI account to unlock company names and AI-powered job matching' 
                  : 'Set up your JobFinder AI account to start posting verified jobs'
                }
              </p>

              {/* Error Display */}
              {error && (
                <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                  <p className="text-red-700 text-sm">{error}</p>
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-6">
                {/* Email */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Email
                  </label>
                  <input
                    type="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    required
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="your@email.com"
                  />
                  <p className="mt-1 text-sm text-gray-500">
                    This email will be used for your account
                  </p>
                </div>

                {/* Password */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Password
                  </label>
                  <input
                    type="password"
                    name="password"
                    value={formData.password}
                    onChange={handleInputChange}
                    required
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="Create a password"
                  />
                  
                  {/* Password Strength */}
                  {passwordStrength && (
                    <div className="mt-2">
                      <div className="flex items-center space-x-2">
                        <span className="text-sm text-gray-600">Strength:</span>
                        <span className={`text-sm font-medium ${getPasswordStrengthColor()}`}>
                          {getPasswordStrengthText()}
                        </span>
                      </div>
                      
                      {/* Password Tips */}
                      <div className="mt-2 space-y-1 text-xs text-gray-500">
                        <p>• Use a mix of capital and lowercase letters, numbers, and symbols</p>
                        <p>• Use a long phrase, like a movie quote</p>
                        <p>• Avoid common, easy-to-guess words</p>
                      </div>
                    </div>
                  )}
                </div>

                {/* Confirm Password */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Confirm Password
                  </label>
                  <input
                    type="password"
                    name="confirm_password"
                    value={formData.confirm_password}
                    onChange={handleInputChange}
                    required
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="Confirm your password"
                  />
                </div>

                {/* Sign In Link */}
                <div className="text-center">
                  <p className="text-sm text-gray-600">
                    Already have an account?{' '}
                    <button
                      type="button"
                      onClick={() => navigate(planType === 'job-seeker-premium' ? '/job-seeker/login' : '/employer/login')}
                      className="text-blue-600 hover:text-blue-700 font-medium"
                    >
                      Sign in
                    </button>
                  </p>
                </div>

                {/* Submit Button */}
                <Button
                  type="submit"
                  size="lg"
                  disabled={isProcessing}
                  className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white py-3 text-lg flex items-center justify-center"
                >
                  {isProcessing ? (
                    <>
                      <Loader2 className="mr-2 w-5 h-5 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <CreditCard className="mr-2 w-5 h-5" />
                      Proceed to Payment
                      <ArrowRight className="ml-2 w-5 h-5" />
                    </>
                  )}
                </Button>

                {/* Security Notice */}
                <div className="text-center">
                  <div className="flex items-center justify-center space-x-2 text-sm text-gray-600">
                    <Lock className="w-4 h-4" />
                    <span>Secure checkout with Stripe</span>
                  </div>
                </div>
              </form>
            </div>
          </div>

          {/* Right Column - Order Summary */}
          <div>
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">
                Order Summary
              </h2>
              <p className="text-gray-600 mb-6">
                Review your subscription details
              </p>

              {/* Plan Details */}
              <div className="bg-gray-50 rounded-lg p-4 mb-6">
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h3 className="font-semibold text-gray-900">{selectedPlan.name}</h3>
                    <p className="text-sm text-gray-600">{selectedPlan.description}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-gray-900">
                      ${selectedPlan.price}/{selectedPlan.period}
                    </div>
                  </div>
                </div>
              </div>

              {/* Features */}
              <div className="mb-6">
                <h4 className="font-semibold text-gray-900 mb-3">What's included:</h4>
                <ul className="space-y-2">
                  {selectedPlan.features.map((feature, index) => (
                    <li key={index} className="flex items-center text-sm text-gray-600">
                      <Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </div>

              {/* Pricing Breakdown */}
              <div className="border-t border-gray-200 pt-4 space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Subtotal</span>
                  <span className="text-gray-900">${selectedPlan.price}/{selectedPlan.period}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Tax</span>
                  <span className="text-gray-900">$0.00</span>
                </div>
                <div className="flex justify-between text-lg font-semibold border-t border-gray-200 pt-2">
                  <span className="text-gray-900">Total</span>
                  <span className="text-gray-900">${selectedPlan.price}/{selectedPlan.period}</span>
                </div>
              </div>

              {/* Payment Methods */}
              <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                <h4 className="font-semibold text-blue-900 mb-2">Accepted Payment Methods</h4>
                <div className="flex items-center space-x-2 text-sm text-blue-700">
                  <CreditCard className="w-4 h-4" />
                  <span>Visa, Mastercard, American Express, Discover</span>
                </div>
              </div>

              {/* Security Notice */}
              <div className="mt-6 text-center">
                <div className="flex items-center justify-center space-x-2 text-sm text-gray-600">
                  <Lock className="w-4 h-4" />
                  <span>Secure checkout with 256-bit encryption</span>
                </div>
              </div>
            </div>

            {/* Footer */}
            <div className="mt-8 text-center text-sm text-gray-500">
              © 2025 JobFinder AI. All rights reserved. | 
              <button 
                onClick={() => navigate('/privacy-policy')}
                className="text-blue-600 hover:text-blue-700 ml-2 bg-transparent border-none p-0 cursor-pointer hover:underline transition-all duration-300"
              >
                Privacy Policy
              </button> | 
              <button 
                onClick={() => navigate('/terms-of-service')}
                className="text-blue-600 hover:text-blue-700 ml-2 bg-transparent border-none p-0 cursor-pointer hover:underline transition-all duration-300"
              >
                Terms of Service
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SubscribePage; 