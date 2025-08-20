import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface Employer {
  id: number;
  email: string;
  company_name: string;
  contact_name: string;
  subscription_status?: string;
}

interface JobSeeker {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  resume_url?: string;
}

type UserType = 'employer' | 'job-seeker';
type User = Employer | JobSeeker;

interface AuthContextType {
  isAuthenticated: boolean;
  userType: UserType | null;
  user: User | null;
  authToken: string | null;
  login: (token: string, userData: User, userType: UserType) => void;
  logout: () => void;
  updateUser: (userData: Partial<User>) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [userType, setUserType] = useState<UserType | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [authToken, setAuthToken] = useState<string | null>(null);

  useEffect(() => {
    // Check for existing authentication on app load
    const token = localStorage.getItem('authToken');
    const storedUserType = localStorage.getItem('userType') as UserType;
    const storedUserData = localStorage.getItem('userData');
    const isAuth = localStorage.getItem('isAuthenticated') === 'true';
    const isTempAuth = localStorage.getItem('isTempAuthenticated') === 'true';

    if (token && storedUserData && storedUserType && (isAuth || isTempAuth)) {
      try {
        const parsedUser = JSON.parse(storedUserData);
        setAuthToken(token);
        setUserType(storedUserType);
        setUser(parsedUser);
        setIsAuthenticated(true);
      } catch (error) {
        console.error('Error parsing stored user data:', error);
        logout();
      }
    }
  }, []);

  const login = (token: string, userData: User, userType: UserType) => {
    localStorage.setItem('authToken', token);
    localStorage.setItem('userData', JSON.stringify(userData));
    localStorage.setItem('userType', userType);
    localStorage.setItem('isAuthenticated', 'true');
    localStorage.removeItem('isTempAuthenticated'); // Clear temp auth
    localStorage.removeItem('tempSessionId'); // Clear temp session
    
    setAuthToken(token);
    setUserType(userType);
    setUser(userData);
    setIsAuthenticated(true);
  };

  const logout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userData');
    localStorage.removeItem('userType');
    localStorage.removeItem('isAuthenticated');
    localStorage.removeItem('isTempAuthenticated');
    localStorage.removeItem('tempSessionId');
    
    setAuthToken(null);
    setUserType(null);
    setUser(null);
    setIsAuthenticated(false);
  };

  const updateUser = (userData: Partial<User>) => {
    if (user) {
      const updatedUser = { ...user, ...userData };
      setUser(updatedUser);
      localStorage.setItem('userData', JSON.stringify(updatedUser));
    }
  };

  const value: AuthContextType = {
    isAuthenticated,
    userType,
    user,
    authToken,
    login,
    logout,
    updateUser
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}; 