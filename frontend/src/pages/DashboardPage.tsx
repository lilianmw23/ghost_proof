import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { 
  Search, 
  CheckCircle, 
  AlertTriangle, 
  TrendingUp,
  Building,
  MapPin,
  Clock,
  Shield,
  Briefcase,
  Users,
  Target
} from 'lucide-react';
import axios from 'axios';
import PageHeaderTemplate from '../components/PageHeaderTemplate';

interface DashboardStats {
  totalSearches: number;
  verifiedJobs: number;
  unverifiedJobs: number;
  totalCompanies: number;
  averageConfidence: number;
  recentSearches: Array<{
    id: string;
    jobTitle: string;
    company: string;
    location: string;
    date: string;
    verificationStatus: string;
    confidenceScore: number;
  }>;
}

const DashboardPage = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState<DashboardStats>({
    totalSearches: 0,
    verifiedJobs: 0,
    unverifiedJobs: 0,
    totalCompanies: 0,
    averageConfidence: 0,
    recentSearches: []
  });
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('trialToken') || localStorage.getItem('authToken');
      
      // For now, we'll use mock data since the backend endpoints are being updated
      // In a real implementation, you'd fetch from /dashboard/stats
      const mockStats: DashboardStats = {
        totalSearches: 12,
        verifiedJobs: 8,
        unverifiedJobs: 3,
        totalCompanies: 7,
        averageConfidence: 87,
        recentSearches: [
          {
            id: '1',
            jobTitle: 'Software Engineer',
            company: 'Google',
            location: 'Mountain View, CA',
            date: '2024-01-15',
            verificationStatus: 'verified',
            confidenceScore: 95
          },
          {
            id: '2',
            jobTitle: 'Product Manager',
            company: 'Microsoft',
            location: 'Seattle, WA',
            date: '2024-01-14',
            verificationStatus: 'verified',
            confidenceScore: 92
          },
          {
            id: '3',
            jobTitle: 'Data Scientist',
            company: 'Amazon',
            location: 'Seattle, WA',
            date: '2024-01-13',
            verificationStatus: 'unverified',
            confidenceScore: 45
          }
        ]
      };
      
      setStats(mockStats);
    } catch (err: any) {
      setError('Failed to load dashboard data');
      console.error('Dashboard error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const getVerificationBadge = (status: string) => {
    switch (status) {
      case 'verified':
        return <Badge variant="default" className="bg-green-100 text-green-800"><CheckCircle className="w-3 h-3 mr-1" />Verified</Badge>;
      case 'unverified':
        return <Badge variant="destructive"><AlertTriangle className="w-3 h-3 mr-1" />Unverified</Badge>;
      default:
        return <Badge variant="outline">{status}</Badge>;
    }
  };

  if (isLoading) {
    return (
      <PageHeaderTemplate>
        <div className="container mx-auto px-4 py-8">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading dashboard...</p>
          </div>
        </div>
      </PageHeaderTemplate>
    );
  }

  return (
    <PageHeaderTemplate>
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Job Search Dashboard
          </h1>
          <p className="text-xl text-gray-600">
            Track your job search progress and verification results
          </p>
        </div>

        {/* Quick Actions */}
        <div className="flex gap-4 mb-8">
          <Button
            onClick={() => navigate('/job-search')}
            className="bg-blue-600 hover:bg-blue-700"
          >
            <Search className="w-4 h-4 mr-2" />
            Search New Jobs
          </Button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Searches</CardTitle>
              <Search className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.totalSearches}</div>
              <p className="text-xs text-muted-foreground">
                Job searches performed
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Verified Jobs</CardTitle>
              <CheckCircle className="h-4 w-4 text-green-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-green-600">{stats.verifiedJobs}</div>
              <p className="text-xs text-muted-foreground">
                Jobs confirmed on company sites
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Companies</CardTitle>
              <Building className="h-4 w-4 text-blue-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-blue-600">{stats.totalCompanies}</div>
              <p className="text-xs text-muted-foreground">
                Unique companies searched
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Avg Confidence</CardTitle>
              <Shield className="h-4 w-4 text-purple-600" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-purple-600">{stats.averageConfidence}%</div>
              <p className="text-xs text-muted-foreground">
                Overall verification confidence
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Recent Searches */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="h-5 w-5" />
              Recent Job Searches
            </CardTitle>
            <CardDescription>
              Your latest job search results and verification status
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {stats.recentSearches.map((search) => (
                <div key={search.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="font-semibold text-gray-900">{search.jobTitle}</h3>
                      {getVerificationBadge(search.verificationStatus)}
                    </div>
                    <div className="flex items-center gap-4 text-sm text-gray-600">
                      <div className="flex items-center gap-1">
                        <Building className="w-4 h-4" />
                        <span>{search.company}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <MapPin className="w-4 h-4" />
                        <span>{search.location}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Clock className="w-4 h-4" />
                        <span>{search.date}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className="bg-blue-50 text-blue-700">
                      <Shield className="w-3 h-3 mr-1" />
                      {search.confidenceScore}% Confidence
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Insights */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-green-600" />
                Search Insights
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Verification Rate</span>
                  <span className="font-medium">
                    {stats.totalSearches > 0 ? Math.round((stats.verifiedJobs / stats.totalSearches) * 100) : 0}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Risk Level</span>
                  <span className="font-medium text-green-600">Low</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Most Active Company</span>
                  <span className="font-medium">Google</span>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target className="h-5 w-5 text-blue-600" />
                Recommendations
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-start gap-2">
                  <div className="w-2 h-2 bg-blue-600 rounded-full mt-2"></div>
                  <span className="text-sm">Focus on verified jobs for higher success rates</span>
                </div>
                <div className="flex items-start gap-2">
                  <div className="w-2 h-2 bg-green-600 rounded-full mt-2"></div>
                  <span className="text-sm">Your search patterns show preference for tech companies</span>
                </div>
                <div className="flex items-start gap-2">
                  <div className="w-2 h-2 bg-purple-600 rounded-full mt-2"></div>
                  <span className="text-sm">Consider expanding location search for more opportunities</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {error && (
          <div className="text-red-600 text-center p-4 bg-red-50 rounded-md mt-6">
            {error}
          </div>
        )}
      </div>
    </PageHeaderTemplate>
  );
};

export default DashboardPage; 