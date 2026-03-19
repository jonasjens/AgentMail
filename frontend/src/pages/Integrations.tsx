import { useState } from "react";
import { api } from "../api/client";

const integrations = [
  {
    name: "PubChem",
    description: "Search 110M+ compounds in NCBI's chemical database",
    status: "connected",
    type: "search",
  },
  {
    name: "UniProt",
    description: "Access protein sequence and functional data",
    status: "connected",
    type: "search",
  },
  {
    name: "ClinicalTrials.gov",
    description: "Browse 450K+ clinical studies worldwide",
    status: "connected",
    type: "search",
  },
  {
    name: "ChEMBL",
    description: "Bioactivity data for drug-like molecules",
    status: "available",
    type: "data",
  },
  {
    name: "EHR / FHIR",
    description: "HIPAA-compliant EHR integration via FHIR R4",
    status: "available",
    type: "connector",
  },
  {
    name: "LIMS",
    description: "Laboratory information management system",
    status: "available",
    type: "connector",
  },
];

export default function Integrations() {
  const [searchQuery, setSearchQuery] = useState("");
  const [searchType, setSearchType] = useState<
    "pubchem" | "uniprot" | "clinicaltrials"
  >("pubchem");
  const [searchResult, setSearchResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;
    setLoading(true);
    setSearchResult(null);
    try {
      let result;
      switch (searchType) {
        case "pubchem":
          result = await api.searchPubChem(searchQuery);
          break;
        case "uniprot":
          result = await api.searchUniProt(searchQuery);
          break;
        case "clinicaltrials":
          result = await api.searchClinicalTrialsGov(searchQuery);
          break;
      }
      setSearchResult(result);
    } catch {
      setSearchResult({ error: "Not found or service unavailable" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Data Integrations</h1>
        <p className="text-gray-500 mt-1">
          Connect to public databases and internal systems
        </p>
      </div>

      {/* Search */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          External Database Search
        </h2>
        <div className="flex gap-3">
          <select
            value={searchType}
            onChange={(e) => setSearchType(e.target.value as any)}
            className="px-4 py-2.5 border border-gray-300 rounded-lg text-sm"
          >
            <option value="pubchem">PubChem</option>
            <option value="uniprot">UniProt</option>
            <option value="clinicaltrials">ClinicalTrials.gov</option>
          </select>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder={
              searchType === "pubchem"
                ? "Compound name (e.g., Aspirin)"
                : searchType === "uniprot"
                ? "Protein or gene (e.g., EGFR)"
                : "Condition (e.g., Breast Cancer)"
            }
            className="flex-1 px-4 py-2.5 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-pharma-500 focus:border-pharma-500"
          />
          <button
            onClick={handleSearch}
            disabled={loading}
            className="px-6 py-2.5 bg-pharma-600 text-white rounded-lg text-sm font-medium hover:bg-pharma-700 disabled:opacity-50 transition-colors"
          >
            {loading ? "Searching..." : "Search"}
          </button>
        </div>

        {searchResult && (
          <div className="mt-4 p-4 bg-gray-50 rounded-lg">
            <pre className="text-xs text-gray-700 overflow-auto max-h-64">
              {JSON.stringify(searchResult, null, 2)}
            </pre>
          </div>
        )}
      </div>

      {/* Integration Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {integrations.map((integration) => (
          <div
            key={integration.name}
            className="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-semibold text-gray-900">
                {integration.name}
              </h3>
              <span
                className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                  integration.status === "connected"
                    ? "bg-green-100 text-green-700"
                    : "bg-gray-100 text-gray-600"
                }`}
              >
                {integration.status}
              </span>
            </div>
            <p className="text-sm text-gray-500">{integration.description}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
