// Thin client for the LinkPulse API. Paths are relative so the same build works behind nginx and the Vite proxy.

export interface Link {
  code: string;
  target_url: string;
  short_url: string;
  clicks: number;
  created_at: string;
}

export async function createLink(url: string): Promise<Link> {
  const response = await fetch("/api/links", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!response.ok) {
    // FastAPI returns { detail } on validation and server errors.
    const body = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(typeof body.detail === "string" ? body.detail : "Request failed");
  }
  return response.json();
}

export async function listLinks(limit = 20): Promise<Link[]> {
  const response = await fetch(`/api/links?limit=${limit}`);
  if (!response.ok) {
    throw new Error("Could not load links");
  }
  return response.json();
}
