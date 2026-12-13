import { FormEvent, useEffect, useState } from "react";
import { createLink, listLinks, Link } from "./api";

export default function App() {
  const [url, setUrl] = useState("");
  const [links, setLinks] = useState<Link[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // Load the most recent links when the page opens.
  useEffect(() => {
    listLinks()
      .then(setLinks)
      .catch((err: Error) => setError(err.message));
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const created = await createLink(url.trim());
      // Newest first, matching the backend ordering.
      setLinks((current) => [created, ...current]);
      setUrl("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="container">
      <h1>LinkPulse</h1>
      <p className="subtitle">Shorten a link and watch the clicks come in.</p>

      <form className="shorten-form" onSubmit={handleSubmit}>
        <input
          type="url"
          required
          placeholder="https://example.com/a/very/long/path"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          aria-label="URL to shorten"
        />
        <button type="submit" disabled={busy}>
          {busy ? "Shortening…" : "Shorten"}
        </button>
      </form>

      {error && <p className="error" role="alert">{error}</p>}

      <table className="links">
        <thead>
          <tr>
            <th>Short link</th>
            <th>Target</th>
            <th className="num">Clicks</th>
          </tr>
        </thead>
        <tbody>
          {links.length === 0 && (
            <tr>
              <td colSpan={3} className="empty">No links yet.</td>
            </tr>
          )}
          {links.map((link) => (
            <tr key={link.code}>
              <td>
                <a href={link.short_url} target="_blank" rel="noreferrer">
                  /s/{link.code}
                </a>
              </td>
              <td className="target">{link.target_url}</td>
              <td className="num">{link.clicks}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
