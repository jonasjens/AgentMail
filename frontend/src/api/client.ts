const API_BASE = "/api/v1";

class ApiClient {
  private token: string | null = null;

  setToken(token: string) {
    this.token = token;
    localStorage.setItem("pharmamind_token", token);
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem("pharmamind_token");
    }
    return this.token;
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem("pharmamind_token");
  }

  private async request<T>(
    path: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string>),
    };

    const token = this.getToken();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || `Request failed: ${response.status}`);
    }

    return response.json();
  }

  // Auth
  async login(email: string, password: string) {
    return this.request<{
      access_token: string;
      user_id: string;
      email: string;
      role: string;
    }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  }

  async register(
    email: string,
    password: string,
    fullName: string,
    organizationName: string
  ) {
    return this.request("/auth/register", {
      method: "POST",
      body: JSON.stringify({
        email,
        password,
        full_name: fullName,
        organization_name: organizationName,
      }),
    });
  }

  // Drug Discovery
  async getCompounds(page = 1, pageSize = 20) {
    return this.request<{
      items: any[];
      total: number;
      page: number;
      page_size: number;
    }>(`/drug-discovery/compounds?page=${page}&page_size=${pageSize}`);
  }

  async createCompound(data: { name: string; smiles: string; source?: string }) {
    return this.request("/drug-discovery/compounds", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async analyzeMolecule(smiles: string) {
    return this.request<any>("/drug-discovery/analyze", {
      method: "POST",
      body: JSON.stringify({ smiles }),
    });
  }

  async getTargets() {
    return this.request<any[]>("/drug-discovery/targets");
  }

  // Clinical Trials
  async getTrials() {
    return this.request<any[]>("/clinical-trials/trials");
  }

  async createTrial(data: any) {
    return this.request("/clinical-trials/trials", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async getTrialDashboard() {
    return this.request<any>("/clinical-trials/dashboard");
  }

  async getAdverseEvents(trialId: string) {
    return this.request<any[]>(
      `/clinical-trials/trials/${trialId}/adverse-events`
    );
  }

  // R&D Pipeline
  async getProjects() {
    return this.request<any[]>("/research/projects");
  }

  async createProject(data: any) {
    return this.request("/research/projects", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async getPipelineDashboard() {
    return this.request<any>("/research/dashboard");
  }

  // AI Engine
  async predictProperties(smiles: string) {
    return this.request<any>("/ai/predict/properties", {
      method: "POST",
      body: JSON.stringify({ smiles }),
    });
  }

  async extractEntities(text: string) {
    return this.request<any>("/ai/nlp/extract-entities", {
      method: "POST",
      body: JSON.stringify({ text }),
    });
  }

  async predictTrialSuccess(data: any) {
    return this.request<any>("/ai/predict/trial-success", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async predictTimeline(stage: string) {
    return this.request<any>("/ai/predict/timeline", {
      method: "POST",
      body: JSON.stringify({ stage }),
    });
  }

  // Integrations
  async searchPubChem(name: string) {
    return this.request<any>(`/integrations/pubchem/compound/${encodeURIComponent(name)}`);
  }

  async searchUniProt(query: string) {
    return this.request<any>(
      `/integrations/uniprot/search?query=${encodeURIComponent(query)}`
    );
  }

  async searchClinicalTrialsGov(condition: string) {
    return this.request<any>(
      `/integrations/clinicaltrials/search?condition=${encodeURIComponent(condition)}`
    );
  }
}

export const api = new ApiClient();
