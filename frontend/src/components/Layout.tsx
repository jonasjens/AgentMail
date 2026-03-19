import { Link, useLocation, useNavigate } from "react-router-dom";
import { clsx } from "clsx";
import { api } from "../api/client";

const navigation = [
  { name: "Dashboard", href: "/", icon: "grid" },
  { name: "Drug Discovery", href: "/drug-discovery", icon: "flask" },
  { name: "Clinical Trials", href: "/clinical-trials", icon: "clipboard" },
  { name: "R&D Pipeline", href: "/pipeline", icon: "git-branch" },
  { name: "AI Analytics", href: "/ai", icon: "brain" },
  { name: "Integrations", href: "/integrations", icon: "link" },
];

export default function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation();
  const navigate = useNavigate();

  const handleLogout = () => {
    api.clearToken();
    navigate("/login");
    window.location.reload();
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 w-64 bg-pharma-950 text-white">
        <div className="p-6">
          <h1 className="text-xl font-bold tracking-tight">
            Pharma<span className="text-pharma-400">Mind</span>
          </h1>
          <p className="text-xs text-pharma-300 mt-1">AI for Pharma & Biotech</p>
        </div>

        <nav className="mt-4 px-3 space-y-1">
          {navigation.map((item) => (
            <Link
              key={item.name}
              to={item.href}
              className={clsx(
                "flex items-center px-3 py-2.5 rounded-lg text-sm font-medium transition-colors",
                location.pathname === item.href
                  ? "bg-pharma-800 text-white"
                  : "text-pharma-200 hover:bg-pharma-900 hover:text-white"
              )}
            >
              {item.name}
            </Link>
          ))}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4">
          <button
            onClick={handleLogout}
            className="w-full px-3 py-2 text-sm text-pharma-300 hover:text-white hover:bg-pharma-900 rounded-lg transition-colors"
          >
            Sign Out
          </button>
        </div>
      </div>

      {/* Main content */}
      <div className="pl-64">
        <main className="p-8">{children}</main>
      </div>
    </div>
  );
}
