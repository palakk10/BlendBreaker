
import {
  Routes,
  Route,
  Navigate
} from "react-router-dom";

import { useAuth } from "./context/AuthContext";

import Navbar from "./components/Navbar";
import DashboardLayout from "./components/DashboardLayout";

import Home from "./pages/Home";
import Examples from "./pages/Examples";
import About from "./pages/About";
import Login from "./pages/Login";

import UserDashboard from "./pages/UserDashboard";
import Detect from "./pages/Detect";
import History from "./pages/History";
import Profile from "./pages/Profile";
import RestoreHistory from "./pages/RestoreHistory";
import AdminPanel from "./pages/AdminPanel";


function LoadingScreen() {
  return (
    <div className="min-h-screen flex items-center justify-center">
      Loading...
    </div>
  );
}


function ProtectedRoute({ children }) {

  const { token, authReady } = useAuth();

  if (!authReady) return <LoadingScreen />;

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  return (
    <DashboardLayout>
      {children}
    </DashboardLayout>
  );
}


function AdminRoute({ children }) {

  const { token, authReady, isAdmin } = useAuth();

  if (!authReady) return <LoadingScreen />;

  if (!token) {
    return <Navigate to="/login" replace />;
  }

  if (!isAdmin) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <DashboardLayout>
      {children}
    </DashboardLayout>
  );
}


function PublicOnlyRoute({ children }) {

  const { token, authReady, isAdmin } = useAuth();

  if (!authReady) return <LoadingScreen />;

  if (token) {
    return (
      <Navigate
        to={isAdmin ? "/admin" : "/dashboard"}
        replace
      />
    );
  }

  return children;
}


function App() {

  return (

    <Routes>

      {/* Public Routes */}

      <Route
        path="/"
        element={
          <>
            <Navbar />
            <Home />
          </>
        }
      />

      <Route
        path="/examples"
        element={
          <>
            <Navbar />
            <Examples />
          </>
        }
      />

      <Route
        path="/about"
        element={
          <>
            <Navbar />
            <About />
          </>
        }
      />

      <Route
        path="/login"
        element={
          <PublicOnlyRoute>
            <Login />
          </PublicOnlyRoute>
        }
      />


      {/* User Routes */}

      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <UserDashboard />
          </ProtectedRoute>
        }
      />

      <Route
        path="/detect"
        element={
          <ProtectedRoute>
            <Detect />
          </ProtectedRoute>
        }
      />

      <Route
        path="/history"
        element={
          <ProtectedRoute>
            <History />
          </ProtectedRoute>
        }
      />

      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <Profile />
          </ProtectedRoute>
        }
      />

      <Route
        path="/restore"
        element={
          <ProtectedRoute>
            <RestoreHistory />
          </ProtectedRoute>
        }
      />


      {/* Admin Route */}

      <Route
        path="/admin"
        element={
          <AdminRoute>
            <AdminPanel />
          </AdminRoute>
        }
      />


      <Route
        path="*"
        element={<Navigate to="/" replace />}
      />

    </Routes>

  );
}


export default App;
