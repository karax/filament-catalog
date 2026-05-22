import axios from "axios";

export interface Filament {
  id: number;
  name: string;
  brand: string | null;
  material_type: string | null;
  color: string | null;
  weight_g: number;
  remaining_g: number | null;
  nozzle_temp: number | null;
  bed_temp: number | null;
  notes: string | null;
}

export interface UsageLog {
  id: number;
  filament_id: number;
  amount_g: number;
  timestamp: string | null;
  notes: string | null;
}

export type FilamentInput = Partial<Omit<Filament, "id">> & { name: string };
export type FilamentPatch = Partial<Omit<Filament, "id">>;

const http = axios.create({ baseURL: "/api" });

export const api = {
  listFilaments: () => http.get<Filament[]>("/filaments").then((r) => r.data),
  getFilament: (id: number) =>
    http.get<Filament>(`/filaments/${id}`).then((r) => r.data),
  createFilament: (input: FilamentInput) =>
    http.post<Filament>("/filaments", input).then((r) => r.data),
  updateFilament: (id: number, patch: FilamentPatch) =>
    http.patch<Filament>(`/filaments/${id}`, patch).then((r) => r.data),
  deleteFilament: (id: number) => http.delete<void>(`/filaments/${id}`),
  listUsage: (id: number) =>
    http.get<UsageLog[]>(`/filaments/${id}/usage`).then((r) => r.data),
  logUsage: (id: number, amount_g: number, notes?: string | null) =>
    http
      .post<UsageLog>(`/filaments/${id}/usage`, { amount_g, notes })
      .then((r) => r.data),
};
