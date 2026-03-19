import StatCard from "../components/StatCard";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from "recharts";

const pipelineData = [
  { stage: "Target Discovery", count: 12 },
  { stage: "Hit ID", count: 8 },
  { stage: "Lead Opt", count: 5 },
  { stage: "Preclinical", count: 4 },
  { stage: "Phase 1", count: 3 },
  { stage: "Phase 2", count: 2 },
  { stage: "Phase 3", count: 1 },
];

const trialPhaseData = [
  { name: "Phase 1", value: 8, color: "#3b82f6" },
  { name: "Phase 2", value: 5, color: "#8b5cf6" },
  { name: "Phase 3", value: 3, color: "#10b981" },
  { name: "Phase 4", value: 1, color: "#f59e0b" },
];

const enrollmentTrend = [
  { month: "Jul", target: 150, actual: 120 },
  { month: "Aug", target: 200, actual: 175 },
  { month: "Sep", target: 250, actual: 230 },
  { month: "Oct", target: 300, actual: 290 },
  { month: "Nov", target: 350, actual: 340 },
  { month: "Dec", target: 400, actual: 385 },
];

export default function Dashboard() {
  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Platform Overview</h1>
        <p className="text-gray-500 mt-1">
          Real-time view across your drug development portfolio
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
        <StatCard
          title="Active Compounds"
          value={142}
          subtitle="32 in screening"
          color="blue"
          trend={{ value: 12, label: "vs last quarter" }}
        />
        <StatCard
          title="Drug Targets"
          value={28}
          subtitle="8 validated"
          color="purple"
        />
        <StatCard
          title="Clinical Trials"
          value={17}
          subtitle="12 actively recruiting"
          color="green"
          trend={{ value: 8, label: "vs last quarter" }}
        />
        <StatCard
          title="R&D Projects"
          value={35}
          subtitle="22 active"
          color="amber"
        />
        <StatCard
          title="Safety Signals"
          value={3}
          subtitle="1 requires review"
          color="red"
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Pipeline funnel */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Development Pipeline
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={pipelineData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="stage" type="category" width={100} fontSize={12} />
              <Tooltip />
              <Bar dataKey="count" fill="#0074c7" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Trial phases */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Trials by Phase
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={trialPhaseData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                dataKey="value"
                label={({ name, value }) => `${name}: ${value}`}
              >
                {trialPhaseData.map((entry, index) => (
                  <Cell key={index} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Enrollment trend */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Enrollment Trend (All Active Trials)
        </h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={enrollmentTrend}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Line
              type="monotone"
              dataKey="target"
              stroke="#94a3b8"
              strokeDasharray="5 5"
              name="Target"
            />
            <Line
              type="monotone"
              dataKey="actual"
              stroke="#0074c7"
              strokeWidth={2}
              name="Actual"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
