import { useState } from "react";
import { api } from "../api/client";

export default function DrugDiscovery() {
  const [smiles, setSmiles] = useState("");
  const [analysis, setAnalysis] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAnalyze = async () => {
    if (!smiles.trim()) return;
    setLoading(true);
    setError("");
    try {
      const result = await api.analyzeMolecule(smiles);
      setAnalysis(result);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Drug Discovery</h1>
        <p className="text-gray-500 mt-1">
          Analyze compounds, screen targets, and optimize leads
        </p>
      </div>

      {/* Molecule Analyzer */}
      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Molecular Analysis
        </h2>
        <div className="flex gap-3 mb-4">
          <input
            type="text"
            value={smiles}
            onChange={(e) => setSmiles(e.target.value)}
            placeholder="Enter SMILES string (e.g., CC(=O)Oc1ccccc1C(=O)O for Aspirin)"
            className="flex-1 px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pharma-500 focus:border-pharma-500 font-mono text-sm"
          />
          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="px-6 py-2.5 bg-pharma-600 text-white rounded-lg font-medium hover:bg-pharma-700 disabled:opacity-50 transition-colors"
          >
            {loading ? "Analyzing..." : "Analyze"}
          </button>
        </div>

        {/* Quick examples */}
        <div className="flex gap-2 mb-4">
          <span className="text-xs text-gray-500">Try:</span>
          {[
            { name: "Aspirin", smiles: "CC(=O)Oc1ccccc1C(=O)O" },
            { name: "Caffeine", smiles: "Cn1c(=O)c2c(ncn2C)n(C)c1=O" },
            { name: "Ibuprofen", smiles: "CC(C)Cc1ccc(cc1)C(C)C(=O)O" },
          ].map((ex) => (
            <button
              key={ex.name}
              onClick={() => setSmiles(ex.smiles)}
              className="text-xs px-2 py-1 bg-gray-100 text-gray-600 rounded hover:bg-gray-200 transition-colors"
            >
              {ex.name}
            </button>
          ))}
        </div>

        {error && (
          <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
            {error}
          </div>
        )}

        {analysis && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6">
            {/* Basic Properties */}
            <div className="space-y-3">
              <h3 className="font-semibold text-gray-900">
                Physicochemical Properties
              </h3>
              <div className="space-y-2 text-sm">
                <PropertyRow label="MW" value={`${analysis.molecular_weight} Da`} />
                <PropertyRow label="Formula" value={analysis.molecular_formula} />
                <PropertyRow label="LogP" value={analysis.logp} />
                <PropertyRow label="HBD" value={analysis.hbd} />
                <PropertyRow label="HBA" value={analysis.hba} />
                <PropertyRow label="TPSA" value={`${analysis.tpsa} A^2`} />
                <PropertyRow label="Rotatable Bonds" value={analysis.rotatable_bonds} />
              </div>
            </div>

            {/* Drug-likeness */}
            <div className="space-y-3">
              <h3 className="font-semibold text-gray-900">Drug-likeness</h3>
              <div className="space-y-2 text-sm">
                <PropertyRow label="QED Score" value={analysis.qed_score} />
                <PropertyRow
                  label="Lipinski Violations"
                  value={analysis.lipinski_violations}
                />
                <PropertyRow
                  label="Synthetic Accessibility"
                  value={analysis.synthetic_accessibility}
                />
                <PropertyRow label="InChIKey" value={analysis.inchi_key} />
              </div>
              {analysis.pains_alerts?.length > 0 && (
                <div className="mt-3 p-3 bg-amber-50 border border-amber-200 rounded-lg">
                  <p className="text-xs font-medium text-amber-800">
                    PAINS Alerts:
                  </p>
                  {analysis.pains_alerts.map((a: string, i: number) => (
                    <p key={i} className="text-xs text-amber-700">
                      {a}
                    </p>
                  ))}
                </div>
              )}
            </div>

            {/* ADMET */}
            <div className="space-y-3">
              <h3 className="font-semibold text-gray-900">ADMET Prediction</h3>
              {analysis.admet && !analysis.admet.error && (
                <div className="space-y-2 text-sm">
                  <PropertyRow
                    label="Absorption"
                    value={analysis.admet.absorption?.human_intestinal_absorption}
                  />
                  <PropertyRow
                    label="BBB Penetrant"
                    value={
                      analysis.admet.distribution?.bbb_penetrant ? "Yes" : "No"
                    }
                  />
                  <PropertyRow
                    label="CYP Risk"
                    value={analysis.admet.metabolism?.cyp_risk}
                  />
                  <PropertyRow
                    label="hERG Risk"
                    value={analysis.admet.toxicity?.herg_risk}
                  />
                  <PropertyRow
                    label="Hepatotoxicity"
                    value={analysis.admet.toxicity?.hepatotoxicity_risk}
                  />
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Compound Library */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">
            Compound Library
          </h2>
          <button className="px-4 py-2 bg-pharma-600 text-white rounded-lg text-sm font-medium hover:bg-pharma-700 transition-colors">
            + Add Compound
          </button>
        </div>
        <div className="text-sm text-gray-500 py-12 text-center">
          Connect to your database to view your compound library.
          <br />
          Use the analyzer above for quick compound evaluation.
        </div>
      </div>
    </div>
  );
}

function PropertyRow({
  label,
  value,
}: {
  label: string;
  value: string | number;
}) {
  return (
    <div className="flex justify-between">
      <span className="text-gray-500">{label}</span>
      <span className="font-medium text-gray-900 font-mono text-xs">
        {String(value)}
      </span>
    </div>
  );
}
