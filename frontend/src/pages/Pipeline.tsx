import StatCard from "../components/StatCard";

const stages = [
  {
    name: "Target Discovery",
    projects: [
      { code: "PM-TD-01", name: "KRAS G12D Inhibitor", status: "active", area: "Oncology" },
      { code: "PM-TD-02", name: "USP1 Degrader", status: "active", area: "Oncology" },
    ],
  },
  {
    name: "Hit Identification",
    projects: [
      { code: "PM-HI-01", name: "JAK3 Selective Inhibitor", status: "active", area: "Immunology" },
    ],
  },
  {
    name: "Lead Optimization",
    projects: [
      { code: "PM-LO-01", name: "PCSK9 siRNA", status: "active", area: "Cardiology" },
      { code: "PM-LO-02", name: "GLP-1R Agonist", status: "on_hold", area: "Metabolic" },
    ],
  },
  {
    name: "Preclinical",
    projects: [
      { code: "PM-PC-01", name: "PM-7291 (EGFR)", status: "active", area: "Oncology" },
    ],
  },
  {
    name: "IND Filing",
    projects: [
      { code: "PM-IND-01", name: "PM-4518 (DPP-IV)", status: "active", area: "Metabolic" },
    ],
  },
  {
    name: "Clinical",
    projects: [
      { code: "PM-CL-01", name: "PM-2105 (PD-L1)", status: "active", area: "Oncology" },
    ],
  },
];

const statusColors: Record<string, string> = {
  active: "border-l-green-500 bg-green-50",
  on_hold: "border-l-amber-500 bg-amber-50",
  completed: "border-l-blue-500 bg-blue-50",
};

export default function Pipeline() {
  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">R&D Pipeline</h1>
        <p className="text-gray-500 mt-1">
          Track programs from discovery through clinical development
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <StatCard title="Total Programs" value={8} color="blue" />
        <StatCard title="Active" value={7} color="green" />
        <StatCard title="On Hold" value={1} color="amber" />
        <StatCard title="Therapeutic Areas" value={4} color="purple" />
      </div>

      {/* Pipeline visualization */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-6">
          Pipeline Overview
        </h2>
        <div className="space-y-6">
          {stages.map((stage) => (
            <div key={stage.name}>
              <div className="flex items-center gap-3 mb-3">
                <h3 className="text-sm font-semibold text-gray-700 uppercase tracking-wider">
                  {stage.name}
                </h3>
                <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full">
                  {stage.projects.length}
                </span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
                {stage.projects.map((project) => (
                  <div
                    key={project.code}
                    className={`border-l-4 rounded-lg p-4 cursor-pointer hover:shadow-md transition-shadow ${
                      statusColors[project.status] || "bg-gray-50"
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-mono text-gray-500">
                        {project.code}
                      </span>
                      <span className="text-xs bg-white px-2 py-0.5 rounded-full text-gray-600 border">
                        {project.area}
                      </span>
                    </div>
                    <p className="mt-1 font-medium text-gray-900 text-sm">
                      {project.name}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
