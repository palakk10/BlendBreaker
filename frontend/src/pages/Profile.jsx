
import { useEffect, useState } from "react";

import { api } from "../services/api";

import { UserCircle, Lock } from "lucide-react";


export default function Profile() {

  const [profile, setProfile] = useState(null);

  const [name, setName] = useState("");

  const [currentPassword, setCurrentPassword] = useState("");

  const [newPassword, setNewPassword] = useState("");

  const [message, setMessage] = useState("");

  const [error, setError] = useState("");

  const [loading, setLoading] = useState(true);


  useEffect(() => {

    const loadProfile = async () => {

      try {

        const response = await api.get("/profile");

        setProfile(response.data);
        setName(response.data.name);

      } catch (err) {

        setError(
          err.response?.data?.detail ||
          "Unable to load profile"
        );

      } finally {
        setLoading(false);
      }
    };

    loadProfile();

  }, []);


  const updateName = async (event) => {

    event.preventDefault();

    setMessage("");
    setError("");

    try {

      const response = await api.put("/profile", {
        name
      });

      setMessage(response.data.message);

      setProfile((previous) => ({
        ...previous,
        name
      }));

      localStorage.setItem("name", name);

    } catch (err) {

      setError(
        err.response?.data?.detail ||
        "Unable to update profile"
      );

    }
  };


  const updatePassword = async (event) => {

    event.preventDefault();

    setMessage("");
    setError("");

    try {

      const response = await api.put("/change-password", {
        current_password: currentPassword,
        new_password: newPassword
      });

      setMessage(response.data.message);

      setCurrentPassword("");
      setNewPassword("");

    } catch (err) {

      setError(
        err.response?.data?.detail ||
        "Unable to change password"
      );

    }
  };


  if (loading) {
    return <div className="p-10 text-center">Loading profile...</div>;
  }


  if (!profile) {
    return (
      <div className="p-10 text-red-600">
        {error || "Profile not available"}
      </div>
    );
  }


  return (

    <div className="max-w-4xl mx-auto space-y-6">

      <div>
        <h2 className="text-2xl font-bold text-gray-800">
          My Profile
        </h2>

        <p className="text-gray-500 mt-1">
          Manage your account information and password.
        </p>
      </div>


      {message && (
        <div className="bg-green-50 text-green-700 p-4 rounded-xl">
          {message}
        </div>
      )}

      {error && (
        <div className="bg-red-50 text-red-600 p-4 rounded-xl">
          {error}
        </div>
      )}


      <div className="bg-white border rounded-2xl p-6 shadow-sm">

        <div className="flex items-center gap-3 mb-6">

          <UserCircle className="text-green-600" size={30} />

          <h3 className="text-lg font-bold">
            Personal Information
          </h3>

        </div>


        <form onSubmit={updateName} className="space-y-4">

          <div>

            <label className="block text-sm font-medium mb-2">
              Full Name
            </label>

            <input
              type="text"
              value={name}
              onChange={(event) => setName(event.target.value)}
              required
              className="w-full border rounded-lg p-3 outline-none focus:ring-2 focus:ring-green-500"
            />

          </div>


          <div>

            <label className="block text-sm font-medium mb-2">
              Email Address
            </label>

            <input
              type="email"
              value={profile.email}
              disabled
              className="w-full border rounded-lg p-3 bg-gray-100 text-gray-500"
            />

          </div>


          <div>

            <label className="block text-sm font-medium mb-2">
              Account Role
            </label>

            <input
              value={profile.role}
              disabled
              className="w-full border rounded-lg p-3 bg-gray-100 text-gray-500 capitalize"
            />

          </div>


          <button
            type="submit"
            className="bg-green-600 text-white px-5 py-3 rounded-lg hover:bg-green-700"
          >
            Save Profile
          </button>

        </form>

      </div>


      <div className="bg-white border rounded-2xl p-6 shadow-sm">

        <div className="flex items-center gap-3 mb-6">

          <Lock className="text-green-600" size={26} />

          <h3 className="text-lg font-bold">
            Change Password
          </h3>

        </div>


        <form onSubmit={updatePassword} className="space-y-4">

          <div>

            <label className="block text-sm font-medium mb-2">
              Current Password
            </label>

            <input
              type="password"
              value={currentPassword}
              onChange={(event) =>
                setCurrentPassword(event.target.value)
              }
              required
              className="w-full border rounded-lg p-3"
            />

          </div>


          <div>

            <label className="block text-sm font-medium mb-2">
              New Password
            </label>

            <input
              type="password"
              value={newPassword}
              onChange={(event) =>
                setNewPassword(event.target.value)
              }
              minLength={8}
              required
              className="w-full border rounded-lg p-3"
            />

          </div>


          <button
            type="submit"
            className="bg-gray-900 text-white px-5 py-3 rounded-lg hover:bg-gray-800"
          >
            Update Password
          </button>

        </form>

      </div>

    </div>

  );

}
