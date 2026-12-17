
import { Link } from "react-router-dom";
import { UserCircle } from "lucide-react";

import Sidebar from "./Sidebar";
import { useAuth } from "../context/AuthContext";

export default function DashboardLayout({ children }) {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-gray-50 flex">

      <Sidebar />

      <div className="flex-1 ml-64">

        {/* Top Header */}
        <header className="bg-white min-h-16 flex items-center justify-between px-8 py-3 border-b border-gray-200">

          <h2 className="text-xl font-bold text-gray-800">
            AI Camouflage System
          </h2>

          {/* My Profile */}
          <Link
            to="/profile"
            className="flex items-center gap-2 px-4 py-2 rounded-lg text-gray-600 hover:text-green-700 hover:bg-green-50 transition"
          >
            <UserCircle size={21} />

            <span className="font-semibold text-sm">
              My Profile
            </span>
          </Link>

        </header>

        {/* Page Content */}
        <main className="p-8">
          {children}
        </main>

      </div>
    </div>
  );
}
