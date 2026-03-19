import { useState } from "react";
import { api } from "../api/client";

export default function AIAnalytics() {
  const [text, setText] = useState("");
  const [nlpResult, setNlpResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleExtract = async () => {
    if (!text.trim()) return;
    setLoading(true);
    try {
      const entities = await api.extractEntities(text);
      setNlpResult(entities);
    } catch {
      // Handle silently
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">AI Analytics</h1>
        <p className="text-gray-500 mt-1">
          Predictive models, NLP, and intelligent insights
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* NLP Entity Extraction */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Biomedical NLP
          </h2>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste a scientific abstract or clinical text to extract entities and relationships..."
            className="w-full h-32 px-4 py-3 border border-gray-300 rounded-lg text-sm resize-none focus:ring-2 focus:ring-pharma-500 focus:border-pharma-500"
          />
          <button
            onClick={handleExtract}
            disabled={loading}
            className="mt-3 px-4 py-2 bg-pharma-600 text-white rounded-lg text-sm font-medium hover:bg-pharma-700 disabled:opacity-50 transition-colors"
          >
            {loading ? "Extracting..." : "Extract Entities"}
          </button>

          {nlpResult && (
            <div className="mt-4 space-y-3">
              <h3 className="text-sm font-semibold text-gray-700">
                Extracted Entities
              </h3>
              <div className="flex flex-wrap gap-2">
                {nlpResult.entities?.map((e: any, i: number) => (
                  <span
                    key={i}
                    className={`text-xs px-2 py-1 rounded-full font-medium ${
                      e.entity_type === "drug"
                        ? "bg-blue-100 text-blue-700"
                        : e.entity_type === "gene"
                        ? "bg-purple-100 text-purple-700"
                        : "bg-amber-100 text-amber-700"
                    }`}
                  >
                    {e.text}{" "}
                    <span className="opacity-60">({e.entity_type})</span>
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Predictive Models */}
        <div className="bg-white rounded-xl border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">
            Predictive Models
          </h2>
          <div className="space-y-4">
            <ModelCard
              title="Trial Success Predictor"
              description="Predict probability of clinical trial success based on phase, indication, enrollment, and safety data"
              status="ready"
            />
            <ModelCard
              title="Enrollment Forecasting"
              description="Forecast enrollment completion dates using site performance and recruitment rate models"
              status="ready"
            />
            <ModelCard
              title="Molecular Property Predictor"
              description="Predict ADMET properties, toxicity, and bioavailability from molecular structure"
              status="ready"
            />
            <ModelCard
              title="Safety Signal Detection"
              description="Real-time adverse event monitoring with proportional reporting ratio analysis"
              status="ready"
            />
            <ModelCard
              title="Drug-Target Interaction"
              description="Predict binding affinity and selectivity for compound-target pairs"
              status="beta"
            />
          </div>
        </div>
      </div>
    </div>
  );
}

function ModelCard({
  title,
  description,
  status,
}: {
  title: string;
  description: string;
  status: "ready" | "beta" | "coming_soon";
}) {
  const statusStyles = {
    ready: "bg-green-100 text-green-700",
    beta: "bg-amber-100 text-amber-700",
    coming_soon: "bg-gray-100 text-gray-500",
  };

  return (
    <div className="border border-gray-200 rounded-lg p-4 hover:border-pharma-300 transition-colors cursor-pointer">
      <div className="flex items-center justify-between mb-1">
        <h3 className="font-medium text-gray-900 text-sm">{title}</h3>
        <span
          className={`text-xs px-2 py-0.5 rounded-full font-medium ${statusStyles[status]}`}
        >
          {status === "coming_soon" ? "Coming Soon" : status}
        </span>
      </div>
      <p className="text-xs text-gray-500">{description}</p>
    </div>
  );
}
