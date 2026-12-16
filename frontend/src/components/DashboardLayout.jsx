import Sidebar from './Sidebar';

export default function DashboardLayout({ children }) {
  return (
    <div className="min-h-screen bg-gray-50 flex">
      <Sidebar />
      <div className="flex-1 ml-64">
        <header className="bg-white h-16 flex items-center justify-between px-8 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-800">AI Camouflage System</h2>
          <div className="flex items-center gap-2">
            {/* <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div> */}
            {/* <span className="text-sm font-semibold text-gray-600">Backend Connected</span> */}
          </div>
        </header>
        <main className="p-8">{children}</main>
      </div>
    </div>
  );
}