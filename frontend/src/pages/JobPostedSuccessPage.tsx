import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { CheckCircle, Shield, ArrowRight, Eye, Plus } from 'lucide-react';

const JobPostedSuccessPage = () => {
  const navigate = useNavigate();

  const handleViewJobs = () => {
    navigate('/job-search');
  };

  const handlePostAnotherJob = () => {
    navigate('/post-job');
  };

  const handleGoToDashboard = () => {
    navigate('/employer/dashboard');
  };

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
            Job Posted Successfully!
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Your job has been posted and is now visible to potential candidates. Our AI will automatically verify and optimize it for better visibility.
          </p>
        </div>

        {/* What Happens Next */}
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-8 mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6 text-center">
            What Happens Next?
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Shield className="w-8 h-8 text-blue-600" />
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">AI Verification</h4>
              <p className="text-sm text-gray-600">
                Our AI will analyze and verify your job posting for authenticity and completeness
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Eye className="w-8 h-8 text-green-600" />
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">Candidate Discovery</h4>
              <p className="text-sm text-gray-600">
                Qualified candidates will be able to find and apply to your position
              </p>
            </div>
            
            <div className="text-center">
              <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Plus className="w-8 h-8 text-purple-600" />
              </div>
              <h4 className="font-semibold text-gray-900 mb-2">Easy Management</h4>
              <p className="text-sm text-gray-600">
                Manage applications, track candidates, and post more jobs from your dashboard
              </p>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button
            onClick={handleViewJobs}
            size="lg"
            className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 text-lg"
          >
            View All Jobs
            <ArrowRight className="ml-2 w-5 h-5" />
          </Button>
          
          <Button
            onClick={handlePostAnotherJob}
            variant="outline"
            size="lg"
            className="border-2 border-gray-300 text-gray-700 hover:border-blue-600 hover:text-blue-600 px-8 py-3 text-lg"
          >
            Post Another Job
          </Button>
          
          <Button
            onClick={handleGoToDashboard}
            variant="outline"
            size="lg"
            className="border-2 border-gray-300 text-gray-700 hover:border-green-600 hover:text-green-600 px-8 py-3 text-lg"
          >
            Go to Dashboard
          </Button>
        </div>

        {/* Additional Info */}
        <div className="mt-12 text-center">
          <div className="bg-blue-50 rounded-lg p-6 max-w-2xl mx-auto">
            <h4 className="font-semibold text-blue-900 mb-2">
              Need to Make Changes?
            </h4>
            <p className="text-blue-700 text-sm mb-4">
              You can edit your job posting, manage applications, and track performance from your employer dashboard.
            </p>
            <Button 
              variant="outline" 
              size="sm" 
              className="border-blue-300 text-blue-700 hover:bg-blue-50"
              onClick={handleGoToDashboard}
            >
              Access Dashboard
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default JobPostedSuccessPage; 