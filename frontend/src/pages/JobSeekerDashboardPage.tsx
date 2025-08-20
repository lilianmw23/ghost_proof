import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { 
  User, 
  Bell, 
  FileText, 
  Search, 
  MapPin, 
  DollarSign, 
  Calendar,
  Shield,
  Zap,
  Eye,
  Download,
  Edit3,
  Star,
  TrendingUp,
  Lock
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';

interface Job {
  id: number;
  title: string;
  company: string;
  location: string;
  salary: string;
  type: string;
  posted_date: string;
  description: string;
  requirements: string;
  match_score: number;
}

interface Resume {
  id: number;
  title: string;
  last_updated: string;
  version: string;
  status: 'active' | 'draft';
}

interface CoverLetter {
  id: number;
  title: string;
  job_title: string;
  company: string;
  last_updated: string;
}

const JobSeekerDashboardPage = () => {
  const navigate = useNavigate();
  const { user, userType, isAuthenticated } = useAuth();
  const [activeTab, setActiveTab] = useState('overview');
  const [jobs, setJobs] = useState<Job[]>([]);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [coverLetters, setCoverLetters] = useState<CoverLetter[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSkills, setSelectedSkills] = useState<string[]>([]);

  useEffect(() => {
    if (!isAuthenticated || userType !== 'job-seeker') {
      navigate('/job-seeker/login');
      return;
    }

    // Load dashboard data
    loadDashboardData();
  }, [isAuthenticated, userType, navigate]);

  const loadDashboardData = async () => {
    try {
      // Load jobs, resumes, and cover letters
      // This would be API calls in a real implementation
      setJobs([
        {
          id: 1,
          title: 'Senior Software Engineer',
          company: 'Tech Corp',
          location: 'San Francisco, CA',
          salary: '$120,000 - $180,000',
          type: 'Full-time',
          posted_date: '2025-01-15',
          description: 'We are looking for a senior software engineer...',
          requirements: '5+ years experience, React, Node.js, AWS',
          match_score: 95
        },
        {
          id: 2,
          title: 'Machine Learning Engineer',
          company: 'AI Startup',
          location: 'Remote',
          salary: '$100,000 - $150,000',
          type: 'Full-time',
          posted_date: '2025-01-14',
          description: 'Join our AI team to build cutting-edge ML models...',
          requirements: '3+ years ML experience, Python, TensorFlow',
          match_score: 88
        }
      ]);

      setResumes([
        {
          id: 1,
          title: 'Software Engineer Resume',
          last_updated: '2025-01-10',
          version: 'v2.1',
          status: 'active'
        }
      ]);

      setCoverLetters([
        {
          id: 1,
          title: 'Tech Company Cover Letter',
          job_title: 'Software Engineer',
          company: 'Tech Corp',
          last_updated: '2025-01-12'
        }
      ]);

      setIsLoading(false);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-green-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading your dashboard...</p>
        </div>
      </div>
    );
  }

  const jobSeeker = user as any;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <button
                onClick={() => navigate('/')}
                className="flex items-center space-x-3 hover:opacity-80 transition-opacity"
              >
                <Shield className="w-8 h-8 text-green-600" />
                <span className="text-xl font-bold text-gray-900">JobFinder AI</span>
              </button>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2 text-sm text-gray-700">
                <User className="w-4 h-4 text-green-600" />
                <span>Welcome, {jobSeeker?.first_name || 'Job Seeker'}</span>
                <span className="text-xs bg-green-100 px-2 py-1 rounded-full text-green-700">
                  Premium
                </span>
              </div>
              <Button
                variant="outline"
                onClick={() => navigate('/job-search')}
                className="border-green-300 text-green-700 hover:bg-green-50"
              >
                <Search className="w-4 h-4 mr-2" />
                Browse Jobs
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Welcome back, {jobSeeker?.first_name || 'Job Seeker'}! 👋
          </h1>
          <p className="text-gray-600">
            Here's what's happening with your job search and premium features
          </p>
        </div>

        {/* Premium Features Banner */}
        <Card className="bg-gradient-to-r from-green-500 to-emerald-600 text-white mb-8">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <Zap className="w-8 h-8" />
                <div>
                  <h3 className="text-xl font-semibold">Premium Features Active</h3>
                  <p className="text-green-100">You have access to all premium features</p>
                </div>
              </div>
              <div className="text-right">
                <div className="text-2xl font-bold">$5.99/month</div>
                <div className="text-green-100 text-sm">Cancel anytime</div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Navigation Tabs */}
        <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg mb-8">
          {[
            { id: 'overview', label: 'Overview', icon: TrendingUp },
            { id: 'jobs', label: 'Job Matches', icon: Search },
            { id: 'resumes', label: 'Resumes', icon: FileText },
            { id: 'cover-letters', label: 'Cover Letters', icon: Edit3 },
            { id: 'notifications', label: 'Notifications', icon: Bell },
            { id: 'privacy', label: 'Data Privacy', icon: Lock }
          ].map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                  activeTab === tab.id
                    ? 'bg-white text-green-700 shadow-sm'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Tab Content */}
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Job Matches */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-lg flex items-center">
                  <Search className="w-5 h-5 mr-2 text-green-600" />
                  Job Matches
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-green-600 mb-2">
                  {jobs.length}
                </div>
                <p className="text-sm text-gray-600">
                  New jobs matching your skills
                </p>
                <Button
                  variant="outline"
                  size="sm"
                  className="mt-3 w-full"
                  onClick={() => setActiveTab('jobs')}
                >
                  View All
                </Button>
              </CardContent>
            </Card>

            {/* Resume Status */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-lg flex items-center">
                  <FileText className="w-5 h-5 mr-2 text-blue-600" />
                  Resume Status
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-blue-600 mb-2">
                  {resumes.length}
                </div>
                <p className="text-sm text-gray-600">
                  Active resumes
                </p>
                <Button
                  variant="outline"
                  size="sm"
                  className="mt-3 w-full"
                  onClick={() => setActiveTab('resumes')}
                >
                  Manage
                </Button>
              </CardContent>
            </Card>

            {/* Notifications */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-lg flex items-center">
                  <Bell className="w-5 h-5 mr-2 text-purple-600" />
                  Smart Alerts
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold text-purple-600 mb-2">
                  12
                </div>
                <p className="text-sm text-gray-600">
                  Job notifications this week
                </p>
                <Button
                  variant="outline"
                  size="sm"
                  className="mt-3 w-full"
                  onClick={() => setActiveTab('notifications')}
                >
                  View Alerts
                </Button>
              </CardContent>
            </Card>
          </div>
        )}

        {activeTab === 'jobs' && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-2xl font-bold text-gray-900">Job Matches</h2>
              <div className="flex space-x-3">
                <Input
                  placeholder="Search jobs..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-64"
                />
                <Button className="bg-green-600 hover:bg-green-700">
                  <Search className="w-4 h-4 mr-2" />
                  Search
                </Button>
              </div>
            </div>

            <div className="grid gap-4">
              {jobs.map((job) => (
                <Card key={job.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex justify-between items-start">
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                          <h3 className="text-xl font-semibold text-gray-900">{job.title}</h3>
                          <div className="flex items-center space-x-1 bg-green-100 px-2 py-1 rounded-full">
                            <Star className="w-4 h-4 text-green-600" />
                            <span className="text-sm font-medium text-green-700">
                              {job.match_score}% Match
                            </span>
                          </div>
                        </div>
                        <div className="flex items-center space-x-4 text-sm text-gray-600 mb-3">
                          <span className="flex items-center">
                            <User className="w-4 h-4 mr-1" />
                            {job.company}
                          </span>
                          <span className="flex items-center">
                            <MapPin className="w-4 h-4 mr-1" />
                            {job.location}
                          </span>
                          <span className="flex items-center">
                            <DollarSign className="w-4 h-4 mr-1" />
                            {job.salary}
                          </span>
                          <span className="flex items-center">
                            <Calendar className="w-4 h-4 mr-1" />
                            {job.posted_date}
                          </span>
                        </div>
                        <p className="text-gray-700 mb-3">{job.description}</p>
                        <div className="text-sm text-gray-600">
                          <strong>Requirements:</strong> {job.requirements}
                        </div>
                      </div>
                      <div className="flex flex-col space-y-2 ml-4">
                        <Button className="bg-green-600 hover:bg-green-700">
                          Apply Now
                        </Button>
                        <Button variant="outline" size="sm">
                          Save Job
                        </Button>
                        <Button variant="outline" size="sm">
                          <Eye className="w-4 h-4 mr-1" />
                          View Details
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'resumes' && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-2xl font-bold text-gray-900">Resume Management</h2>
              <Button className="bg-green-600 hover:bg-green-700">
                <FileText className="w-4 h-4 mr-2" />
                Create New Resume
              </Button>
            </div>

            <div className="grid gap-4">
              {resumes.map((resume) => (
                <Card key={resume.id}>
                  <CardContent className="p-6">
                    <div className="flex justify-between items-center">
                      <div>
                        <h3 className="text-xl font-semibold text-gray-900 mb-2">{resume.title}</h3>
                        <div className="flex items-center space-x-4 text-sm text-gray-600">
                          <span>Version: {resume.version}</span>
                          <span>Last updated: {resume.last_updated}</span>
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            resume.status === 'active' 
                              ? 'bg-green-100 text-green-700' 
                              : 'bg-gray-100 text-gray-700'
                          }`}>
                            {resume.status}
                          </span>
                        </div>
                      </div>
                      <div className="flex space-x-2">
                        <Button variant="outline" size="sm">
                          <Edit3 className="w-4 h-4 mr-1" />
                          Edit
                        </Button>
                        <Button variant="outline" size="sm">
                          <Download className="w-4 h-4 mr-1" />
                          Download
                        </Button>
                        <Button variant="outline" size="sm">
                          <Eye className="w-4 h-4 mr-1" />
                          Preview
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'cover-letters' && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-2xl font-bold text-gray-900">Cover Letters</h2>
              <Button className="bg-green-600 hover:bg-green-700">
                <Edit3 className="w-4 h-4 mr-2" />
                Create New Cover Letter
              </Button>
            </div>

            <div className="grid gap-4">
              {coverLetters.map((letter) => (
                <Card key={letter.id}>
                  <CardContent className="p-6">
                    <div className="flex justify-between items-center">
                      <div>
                        <h3 className="text-xl font-semibold text-gray-900 mb-2">{letter.title}</h3>
                        <div className="flex items-center space-x-4 text-sm text-gray-600">
                          <span>Job: {letter.job_title}</span>
                          <span>Company: {letter.company}</span>
                          <span>Last updated: {letter.last_updated}</span>
                        </div>
                      </div>
                      <div className="flex space-x-2">
                        <Button variant="outline" size="sm">
                          <Edit3 className="w-4 h-4 mr-1" />
                          Edit
                        </Button>
                        <Button variant="outline" size="sm">
                          <Download className="w-4 h-4 mr-1" />
                          Download
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'notifications' && (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Smart Notifications</h2>
            <Card>
              <CardContent className="p-6">
                <div className="space-y-4">
                  <div className="flex items-center space-x-3 p-3 bg-green-50 rounded-lg">
                    <Bell className="w-5 h-5 text-green-600" />
                    <div>
                      <h4 className="font-medium text-green-900">New Job Match</h4>
                      <p className="text-sm text-green-700">
                        Senior Software Engineer at Tech Corp matches your skills (95% match)
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-blue-50 rounded-lg">
                    <Bell className="w-5 h-5 text-blue-600" />
                    <div>
                      <h4 className="font-medium text-blue-900">Salary Update</h4>
                      <p className="text-sm text-blue-700">
                        Machine Learning Engineer position now offers $120,000 - $160,000
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {activeTab === 'privacy' && (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">Data Privacy Protection</h2>
            <Card>
              <CardContent className="p-6">
                <div className="space-y-4">
                  <div className="flex items-start space-x-3">
                    <Lock className="w-6 h-6 text-green-600 mt-1" />
                    <div>
                      <h4 className="font-semibold text-gray-900">Your Data is Protected</h4>
                      <p className="text-gray-600">
                        We ensure your resume, cover letter, and personal information are never shared with 
                        big tech companies like Google, Facebook, or other data harvesting platforms without 
                        your explicit consent.
                      </p>
                    </div>
                  </div>
                  <div className="flex items-start space-x-3">
                    <Shield className="w-6 h-6 text-blue-600 mt-1" />
                    <div>
                      <h4 className="font-semibold text-gray-900">Privacy Features</h4>
                      <ul className="text-gray-600 space-y-1">
                        <li>• End-to-end encryption for sensitive documents</li>
                        <li>• No third-party data sharing</li>
                        <li>• GDPR and CCPA compliant</li>
                        <li>• You control who sees your information</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
};

export default JobSeekerDashboardPage; 