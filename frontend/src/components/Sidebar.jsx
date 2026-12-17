
import { NavLink, useNavigate } from "react-router-dom";

import {
  LayoutDashboard,
  ScanSearch,
  History,
  LogOut,
  Leaf,
  Archive
} from "lucide-react";

import { useAuth } from "../context/AuthContext";

export default function Sidebar() {
  const { logout, user, isAdmin } = useAuth();
  const navigate = useNavigate();

  const userLinks = [
    {
      name: "Dashboard",
      path: "/dashboard",
      icon: LayoutDashboard
    },
    {
      name: "Detect Camouflage",
      path: "/detect",
      icon: ScanSearch
    },
    {
      name: "History",
      path: "/history",
      icon: History
    },
    {
      name: "Restore History",
      path: "/restore",
      icon: Archive
    }
  ];

  // Admin is already inside the Admin Panel.
  // No extra Admin Panel link is needed in the sidebar.
  const links = isAdmin ? [] : userLinks;

  const handleLogout = () => {
    logout();
    navigate("/", { replace: true });
  };

  return (
    <div className="w-64 bg-gray-900 text-white min-h-screen fixed left-0 top-0 flex flex-col shadow-2xl z-50">

      {/* Logo */}
      <div className="p-6 flex items-center gap-3 border-b border-gray-800">
        <div className="bg-green-600 p-2 rounded-lg">
          <Leaf className="w-6 h-6" />
        </div>

        <h1 className="text-xl font-extrabold tracking-wider">
          BlendBreaker
        </h1>
      </div>

      {/* Logged-in user details */}
      <div className="px-5 py-5 border-b border-gray-800">
        <p className="text-white font-semibold">
          {user?.name || "User"}
        </p>

        <p className="text-gray-400 text-xs mt-1">
          {user?.email}
        </p>

        <p className="text-green-400 text-xs mt-2 uppercase">
          {user?.role || "user"}
        </p>
      </div>

      {/* Navigation */}
      <div className="flex-1 py-6 px-4 space-y-2">
        {links.map((link) => {
          const Icon = link.icon;

          return (
            <NavLink
              key={link.path}
              to={link.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
                  isActive
                    ? "bg-green-600 text-white shadow-lg"
                    : "text-gray-400 hover:bg-gray-800 hover:text-white"
                }`
              }
            >
              <Icon className="w-5 h-5" />

              <span className="font-semibold text-sm">
                {link.name}
              </span>
            </NavLink>
          );
        })}
      </div>

      {/* Logout */}
      <div className="p-4 border-t border-gray-800">
        <button
          onClick={handleLogout}
          className="flex items-center gap-3 px-4 py-3 w-full rounded-xl text-red-400 hover:bg-red-500/10 hover:text-red-300 transition"
        >
          <LogOut className="w-5 h-5" />

          <span className="font-semibold text-sm">
            Logout
          </span>
        </button>
      </div>

    </div>
  );
}
