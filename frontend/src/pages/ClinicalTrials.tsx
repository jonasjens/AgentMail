import StatCard from "../components/StatCard";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const sampleTrials = [
  {
    id: "1",
    protocol: "PM-001",
    title: "Phase 2 Study of PM-7291 in Advanced NSCLC",
    phase: "Phase 2",
    status: "Recruiting",
    indication: "Non-Small Cell Lung Cancer",
    enrollment: "145/300",
    sites: 24,
  },
  {
    id: "2",
    protocol: "PM-002",
    title: "Phase 3 Study of PM-4518 in Type 2 Diabetes",
    phase: "Phase 3",
    status: "Active",
    indication: "Type 2 Diabetes Mellitus",
    enrollment: "892/1200",
    sites: 48,
  },
  {
    id: "3",
    protocol: "PM-003",
    title: "Phase 1 SAD/MAD Study of PM-9103",
    phase: "Phase 1",
    status: "Recruiting",
    indication: "Rheumatoid Arthritis",
    enrollment: "24/60",
    sites: 6,
  },
];

const aeData = [
  { term: "Nausea", count: 45 },
  { term: "Fatigue", count: 38 },
  { term: "Headache", count: 32 },
  { term: "Diarrhea", count: 21 },
  { term: "Rash", count: 15 },
];

const statusColors: Record<string, string> = {
  Recruiting: "bg-green-100 text-green-700",
  Active: "bg-blue-100 text-blue-700",
  Completed: "bg-gray-100 text-gray-700",
  Suspended: "bg-amber-100 text-amber-700",
};

export default function ClinicalTrials() {
  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Clinical Trials</h1>
        <p className="text-gray-500 mt-1">
          Manage trials, monitor safety, and track enrollment
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <StatCard title="Active Trials" value={12} color="blue" />
        <StatCard title="Total Enrolled" value="1,061" color="green" />
        <StatCard title="Active Sites" value={78} color="purple" />
        <StatCard
          title="SAEs This Month"
          value={3}
          subtitle="0 unexpected"
          color="red"
        />
      </div>

      {/* Trial Table */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Trial Portfolio</h2>
          <button className="px-4 py-2 bg-pharma-600 text-white rounded-lg text-sm font-medium hover:bg-pharma-700 transition-colors">
            + New Trial
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-2 font-medium text-gray-500">
                  Protocol
                </th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">
                  Title
                </th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">
                  Phase
                </th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">
                  Status
                </th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">
                  Enrollment
                </th>
                <th className="text-left py-3 px-2 font-medium text-gray-500">
                  Sites
                </th>
              </tr>
            </thead>
            <tbody>
              {sampleTrials.map((trial) => (
                <tr
                  key={trial.id}
                  className="border-b border-gray-100 hover:bg-gray-50 cursor-pointer"
                >
                  <td className="py-3 px-2 font-mono text-pharma-600 font-medium">
                    {trial.protocol}
                  </td>
                  <td className="py-3 px-2 max-w-md truncate">{trial.title}</td>
                  <td className="py-3 px-2">{trial.phase}</td>
                  <td className="py-3 px-2">
                    <span
                      className={`px-2 py-1 rounded-full text-xs font-medium ${
                        statusColors[trial.status] || "bg-gray-100"
                      }`}
                    >
                      {trial.status}
                    </span>
                  </td>
                  <td className="py-3 px-2 font-mono">{trial.enrollment}</td>
                  <td className="py-3 px-2">{trial.sites}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Adverse Events */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Adverse Events (All Trials)
        </h2>
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={aeData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="term" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" fill="#ef4444" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
