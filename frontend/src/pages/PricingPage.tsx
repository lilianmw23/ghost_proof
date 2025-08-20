import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Building2, Check, ArrowRight, Star, Users, Shield, Zap, Headphones, Plus, Minus } from 'lucide-react';

const PricingPage: React.FC = () => {
  const navigate = useNavigate();
  const [expandedPlans, setExpandedPlans] = useState<{ [key: string]: boolean }>({});
  const [isAnnual, setIsAnnual] = useState(false);

  const togglePlanExpansion = (planName: string) => {
    if (planName === 'showAllFAQs') {
      // Show all FAQs
      setExpandedPlans(prev => ({
        ...prev,
        faq1: true,
        faq2: true,
        faq3: true,
        faq4: true,
        faq5: true,
        faq6: true
      }));
    } else if (planName === 'hideAllFAQs') {
      // Hide all FAQs
      setExpandedPlans(prev => ({
        ...prev,
        faq1: false,
        faq2: false,
        faq3: false,
        faq4: false,
        faq5: false,
        faq6: false
      }));
    } else {
      // Toggle individual items
      setExpandedPlans(prev => ({
        ...prev,
        [planName]: !prev[planName]
      }));
    }
  };

  const plans = [
    {
      name: "Starter",
      monthlyPrice: "29",
      annualPrice: "19",
      period: "month",
      description: "Perfect for small businesses and startups",
      popular: false,
      color: "from-blue-500 to-blue-600",
      features: [
        "Up to 10 job postings",
        "Basic AI job verification",
        "Standard candidate matching",
        "Email support",
        "Basic analytics dashboard",
        "Job posting templates"
      ],
      participants: "10 Jobs",
      cta: "Get Started"
    },
    {
      name: "Professional",
      monthlyPrice: "79",
      annualPrice: "59",
      period: "month",
      description: "Ideal for growing companies and teams",
      popular: true,
      color: "from-purple-500 to-purple-600",
      features: [
        "Up to 50 job postings",
        "Advanced AI job verification",
        "Premium candidate matching",
        "Priority email support",
        "Advanced analytics & reporting",
        "Custom job posting templates",
        "Team collaboration tools",
        "Integration with ATS systems"
      ],
      participants: "50 Jobs",
      cta: "Most Popular"
    },
    {
      name: "Enterprise",
      monthlyPrice: "199",
      annualPrice: "149",
      period: "month",
      description: "For large organizations with complex hiring needs",
      popular: false,
      color: "from-indigo-500 to-indigo-600",
      features: [
        "Unlimited job postings",
        "Enterprise AI verification",
        "Advanced candidate matching",
        "24/7 phone & email support",
        "Custom analytics & reporting",
        "White-label solutions",
        "API access",
        "Dedicated account manager",
        "Custom integrations",
        "Advanced security features"
      ],
      participants: "Unlimited",
      cta: "Contact Sales"
    }
  ];

  const handlePlanSelection = (planName: string) => {
    if (planName === "Enterprise") {
      navigate('/contact-sales');
    } else if (planName === "Starter") {
      navigate(`/subscribe?plan=basic&billing=${isAnnual ? 'annual' : 'monthly'}`);
    } else if (planName === "Professional") {
      navigate(`/subscribe?plan=premium&billing=${isAnnual ? 'annual' : 'monthly'}`);
    } else {
      const selectedPlan = plans.find(p => p.name === planName);
      const price = isAnnual ? selectedPlan?.annualPrice : selectedPlan?.monthlyPrice;
      navigate('/subscribe', { 
        state: { 
          plan: planName.toLowerCase().replace(' ', '-'),
          price: price,
          billing: isAnnual ? 'annual' : 'monthly'
        } 
      });
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => navigate('/')}
                className="flex items-center space-x-4 hover:opacity-80 transition-opacity"
              >
                <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
                  <Building2 className="w-6 h-6 text-white" />
                </div>
                <h1 className="text-2xl font-bold text-gray-900">JobFinder AI</h1>
              </button>
            </div>
            <div className="flex items-center space-x-4">
              <Button
                onClick={() => navigate('/contact-sales')}
                variant="outline"
                className="border-gray-300 text-gray-700 hover:bg-gray-50"
              >
                Contact Sales
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Hero Section */}
      <div className="bg-white py-16">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <div className="inline-flex items-center space-x-2 bg-blue-50 border border-blue-200 rounded-full px-4 py-2 mb-6">
            <Building2 className="w-4 h-4 text-blue-600" />
            <span className="text-sm font-medium text-blue-700">Employer Pricing Plans</span>
          </div>
          
          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6 leading-tight">
            Choose Your
            <span className="block bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Hiring Plan
            </span>
          </h1>
          
          <p className="text-xl text-gray-600 max-w-3xl mx-auto leading-relaxed mb-8">
            Transform your hiring process with AI-powered job verification, smart candidate matching, 
            and comprehensive analytics. Choose the plan that fits your business needs.
          </p>

          {/* Monthly/Annual Toggle */}
          <div className="flex items-center justify-center space-x-4 mb-8">
            <span className={`text-lg font-medium ${!isAnnual ? 'text-gray-900' : 'text-gray-500'}`}>
              Monthly
            </span>
            <button
              onClick={() => setIsAnnual(!isAnnual)}
              className={`relative inline-flex h-8 w-16 items-center rounded-full transition-colors ${
                isAnnual ? 'bg-blue-600' : 'bg-gray-200'
              }`}
            >
              <span
                className={`inline-block h-6 w-6 transform rounded-full bg-white transition-transform ${
                  isAnnual ? 'translate-x-9' : 'translate-x-1'
                }`}
              />
            </button>
            <span className={`text-lg font-medium ${isAnnual ? 'text-gray-900' : 'text-gray-500'}`}>
              Annual
            </span>
            {isAnnual && (
              <span className="bg-green-100 text-green-800 text-sm font-medium px-3 py-1 rounded-full">
                Save up to 34%
              </span>
            )}
          </div>

          <div className="flex items-center justify-center space-x-4 text-sm text-gray-500">
            <span>USD</span>
            <span>•</span>
            <span>{isAnnual ? 'Billed annually' : 'Billed monthly'}</span>
            <span>•</span>
            <span>No setup fees</span>
          </div>
        </div>
      </div>

      {/* Pricing Cards */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {plans.map((plan, index) => (
            <div
              key={plan.name}
              className={`relative bg-white rounded-2xl shadow-lg border-2 ${
                plan.popular ? 'border-purple-500 shadow-xl scale-105' : 'border-gray-200'
              } hover:shadow-2xl transition-all duration-300`}
            >
              {plan.popular && (
                <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                  <span className="bg-gradient-to-r from-purple-500 to-purple-600 text-white px-6 py-2 rounded-full text-sm font-semibold shadow-lg">
                    Most Popular
                  </span>
                </div>
              )}

              <div className="p-8">
                <div className="text-center mb-8">
                  <h2 className="text-2xl font-bold text-gray-900 mb-2">{plan.name}</h2>
                  <p className="text-gray-600 mb-6">{plan.description}</p>
                  
                  <div className="mb-6">
                    <div className="flex items-center justify-center space-x-2 mb-2">
                      <span className="text-5xl font-bold text-gray-900">
                        ${isAnnual ? plan.annualPrice : plan.monthlyPrice}
                      </span>
                      <span className="text-xl text-gray-600">/{plan.period}</span>
                    </div>
                    
                    {isAnnual && (
                      <div className="text-center mb-2">
                        <span className="text-sm text-gray-500 line-through">
                          ${plan.monthlyPrice}/{plan.period}
                        </span>
                        <span className="text-sm text-green-600 font-medium ml-2">
                          Save ${parseInt(plan.monthlyPrice) - parseInt(plan.annualPrice)}/{plan.period}
                        </span>
                        <div className="text-xs text-green-600 mt-1">
                          ({Math.round(((parseInt(plan.monthlyPrice) - parseInt(plan.annualPrice)) / parseInt(plan.monthlyPrice)) * 100)}% off)
                        </div>
                      </div>
                    )}
                  </div>

                  <div className="text-sm text-gray-500 mb-6">
                    <strong>{plan.participants}</strong> included
                  </div>

                  <Button
                    onClick={() => handlePlanSelection(plan.name)}
                    className={`w-full ${
                      plan.popular 
                        ? 'bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700' 
                        : 'bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700'
                    } text-white py-3 px-6 text-lg font-semibold rounded-xl transition-all duration-200`}
                  >
                    {plan.cta}
                    {plan.name !== "Enterprise" && <ArrowRight className="ml-2 w-5 h-5" />}
                  </Button>
                </div>

                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-semibold text-gray-900">What's Included:</h3>
                    <button
                      onClick={() => togglePlanExpansion(plan.name)}
                      className="flex items-center justify-center w-8 h-8 rounded-full border border-gray-300 hover:border-gray-400 transition-colors group"
                      title={expandedPlans[plan.name] ? "Hide features" : "Show features"}
                    >
                      {expandedPlans[plan.name] ? (
                        <Minus className="w-4 h-4 text-gray-600" />
                      ) : (
                        <Plus className="w-4 h-4 text-gray-600" />
                      )}
                    </button>
                  </div>
                  
                  {!expandedPlans[plan.name] && (
                    <div className="text-center py-4">
                      <button
                        onClick={() => togglePlanExpansion(plan.name)}
                        className="text-sm text-blue-600 hover:text-blue-700 font-medium flex items-center justify-center space-x-1 mx-auto"
                      >
                        <Plus className="w-4 h-4" />
                        <span>See what's included</span>
                      </button>
                    </div>
                  )}
                  
                  {expandedPlans[plan.name] && (
                    <div className="space-y-3 pt-2">
                      {plan.features.map((feature, featureIndex) => (
                        <div key={featureIndex} className="flex items-center space-x-3">
                          <div className="w-5 h-5 bg-gradient-to-br from-green-500 to-emerald-500 rounded-lg flex items-center justify-center flex-shrink-0">
                            <Check className="w-3 h-3 text-white" />
                          </div>
                          <span className="text-gray-700 text-sm">{feature}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Feature Comparison Table */}
      <div className="bg-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Compare Plans
            </h2>
            <p className="text-lg text-gray-600">
              See how our plans stack up against each other
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full border border-gray-200 rounded-lg">
              <thead>
                <tr className="bg-gray-50">
                  <th className="text-left py-6 px-8 text-xl font-bold text-gray-900 border-b border-gray-200">
                    Features
                  </th>
                  <th className="text-center py-6 px-8 text-xl font-bold text-gray-900 border-b border-gray-200">
                    Starter
                  </th>
                  <th className="text-center py-6 px-8 text-xl font-bold text-gray-900 border-b border-gray-200">
                    Professional
                  </th>
                  <th className="text-center py-6 px-8 text-xl font-bold text-gray-900 border-b border-gray-200">
                    Enterprise
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {/* Job Postings */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Job Postings</td>
                  <td className="py-4 px-8 text-center text-gray-600">Up to 10</td>
                  <td className="py-4 px-8 text-center text-gray-600">Up to 50</td>
                  <td className="py-4 px-8 text-center text-gray-600">Unlimited</td>
                </tr>
                
                {/* AI Job Verification */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">AI Job Verification</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* Candidate Matching */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Candidate Matching</td>
                  <td className="py-4 px-8 text-center text-gray-600">Standard</td>
                  <td className="py-4 px-8 text-center text-gray-600">Premium</td>
                  <td className="py-4 px-8 text-center text-gray-600">Advanced</td>
                </tr>
                
                {/* Support */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Support</td>
                  <td className="py-4 px-8 text-center text-gray-600">Email</td>
                  <td className="py-4 px-8 text-center text-gray-600">Priority Email</td>
                  <td className="py-4 px-8 text-center text-gray-600">24/7 Phone & Email</td>
                </tr>
                
                {/* Analytics */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Analytics Dashboard</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* Job Templates */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Job Templates</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* Team Collaboration */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Team Collaboration</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* ATS Integration */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">ATS Integration</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* API Access */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">API Access</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* White Label */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">White Label Solutions</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* Custom Integrations */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Custom Integrations</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
                
                {/* Dedicated Account Manager */}
                <tr className="hover:bg-gray-50">
                  <td className="py-4 px-8 font-semibold text-gray-900 text-lg">Dedicated Account Manager</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center text-gray-400">-</td>
                  <td className="py-4 px-8 text-center">
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mx-auto">
                      <Check className="w-4 h-4 text-white" />
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 py-16">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-white mb-4">
            Ready to Transform Your Hiring?
          </h2>
          <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
            Join thousands of employers who trust JobFinder AI to find their perfect hires. 
            {isAnnual ? ' Save up to 20% with annual billing.' : ' Start with a free trial today.'}
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button
              onClick={() => handlePlanSelection('Starter')}
              size="lg"
              className="bg-white text-blue-600 hover:bg-blue-50 px-8 py-4 text-lg font-semibold rounded-xl shadow-xl hover:shadow-2xl transition-all duration-300"
            >
              <Building2 className="w-6 h-6 mr-3" />
              Start with Starter Plan
              <ArrowRight className="ml-3 w-6 h-6" />
            </Button>
            <Button
              onClick={() => navigate('/contact-sales')}
              size="lg"
              className="bg-transparent border-2 border-white text-white hover:bg-white hover:text-blue-600 px-8 py-4 text-lg font-semibold rounded-xl transition-all duration-300"
            >
              Contact Sales
            </Button>
          </div>
        </div>
      </div>

      {/* FAQ Section */}
      <div className="bg-white py-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Frequently Asked Questions
            </h2>
            <div className="flex items-center justify-center space-x-4">
              <button
                onClick={() => togglePlanExpansion('showAllFAQs')}
                className="text-blue-600 hover:text-blue-700 font-medium text-sm"
              >
                Show All
              </button>
              <span className="text-gray-400">|</span>
              <button
                onClick={() => togglePlanExpansion('hideAllFAQs')}
                className="text-blue-600 hover:text-blue-700 font-medium text-sm"
              >
                Hide All
              </button>
            </div>
          </div>
          
          <div className="space-y-4">
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => togglePlanExpansion('faq1')}
                className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
              >
                <h3 className="text-lg font-semibold text-gray-900">
                  What does my subscription include?
                </h3>
                {expandedPlans['faq1'] ? (
                  <Minus className="w-5 h-5 text-gray-600" />
                ) : (
                  <Plus className="w-5 h-5 text-gray-600" />
                )}
              </button>
              {expandedPlans['faq1'] && (
                <div className="px-6 pb-4 border-t border-gray-200">
                  <p className="text-gray-600 pt-4">
                    Each plan includes unlimited job postings (within your limit), AI-powered job verification, 
                    candidate matching, and access to our analytics dashboard. Higher-tier plans include additional 
                    features like priority support, advanced analytics, and API access.
                  </p>
                </div>
              )}
            </div>
            
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => togglePlanExpansion('faq2')}
                className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
              >
                <h3 className="text-lg font-semibold text-gray-900">
                  Can I change my plan later?
                </h3>
                {expandedPlans['faq2'] ? (
                  <Minus className="w-5 h-5 text-gray-600" />
                ) : (
                  <Plus className="w-5 h-5 text-gray-600" />
                )}
              </button>
              {expandedPlans['faq2'] && (
                <div className="px-6 pb-4 border-t border-gray-200">
                  <p className="text-gray-600 pt-4">
                    Yes! You can upgrade or downgrade your plan at any time. Changes take effect immediately, 
                    and we'll prorate any billing adjustments.
                  </p>
                </div>
              )}
            </div>
            
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => togglePlanExpansion('faq3')}
                className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
              >
                <h3 className="text-lg font-semibold text-gray-900">
                  Is there a free trial?
                </h3>
                {expandedPlans['faq3'] ? (
                  <Minus className="w-5 h-5 text-gray-600" />
                ) : (
                  <Plus className="w-5 h-5 text-gray-600" />
                )}
              </button>
              {expandedPlans['faq3'] && (
                <div className="px-6 pb-4 border-t border-gray-200">
                  <p className="text-gray-600 pt-4">
                    Yes! We offer a 14-day free trial for all plans. No credit card required to start. 
                    You can cancel anytime during the trial period.
                  </p>
                </div>
              )}
            </div>
            
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => togglePlanExpansion('faq4')}
                className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
              >
                <h3 className="text-lg font-semibold text-gray-900">
                  What kind of support do you provide?
                </h3>
                {expandedPlans['faq4'] ? (
                  <Minus className="w-5 h-5 text-gray-600" />
                ) : (
                  <Plus className="w-5 h-5 text-gray-600" />
                )}
              </button>
              {expandedPlans['faq4'] && (
                <div className="px-6 pb-4 border-t border-gray-200">
                  <p className="text-gray-600 pt-4">
                    Starter plans include email support, Professional plans get priority email support, 
                    and Enterprise plans include 24/7 phone and email support with a dedicated account manager.
                  </p>
                </div>
              )}
            </div>
            
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => togglePlanExpansion('faq5')}
                className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
              >
                <h3 className="text-lg font-semibold text-gray-900">
                  How does the AI job verification work?
                </h3>
                {expandedPlans['faq5'] ? (
                  <Minus className="w-5 h-5 text-gray-600" />
                ) : (
                  <Plus className="w-5 h-5 text-gray-600" />
                )}
              </button>
              {expandedPlans['faq5'] && (
                <div className="px-6 pb-4 border-t border-gray-200">
                  <p className="text-gray-600 pt-4">
                    Our AI analyzes job postings to detect fake jobs, expired positions, and verify company legitimacy. 
                    It uses machine learning to identify patterns and provide confidence scores for each job posting.
                  </p>
                </div>
              )}
            </div>
            
            <div className="border border-gray-200 rounded-lg">
              <button
                onClick={() => togglePlanExpansion('faq6')}
                className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
              >
                <h3 className="text-lg font-semibold text-gray-900">
                  Can I integrate with my existing ATS?
                </h3>
                {expandedPlans['faq6'] ? (
                  <Minus className="w-5 h-5 text-gray-600" />
                ) : (
                  <Plus className="w-5 h-5 text-gray-600" />
                )}
              </button>
              {expandedPlans['faq6'] && (
                <div className="px-6 pb-4 border-t border-gray-200">
                  <p className="text-gray-600 pt-4">
                    Yes! Professional and Enterprise plans include ATS integration capabilities. We support 
                    popular systems like Workday, BambooHR, Greenhouse, and others. Enterprise plans also 
                    include custom integration development.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <div className="bg-gray-900 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <div className="w-12 h-12 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center mx-auto mb-4">
              <Building2 className="w-7 h-7 text-white" />
            </div>
            <p className="text-gray-400 text-sm">
              © 2025 JobFinder AI. All rights reserved.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PricingPage; 