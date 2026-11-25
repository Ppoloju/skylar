import { useCallback, useEffect, useRef, useState } from "react";

import { api, headers } from "../api/client";
import type { DocumentList, KnowledgeDocument } from "../api/types";

function readableSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} kB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function KnowledgeView() {
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const fileInput = useRef<HTMLInputElement | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const body = await api<DocumentList>("/api/documents");
      setDocuments(body.documents);
      setError("");
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not load documents");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  async function upload(file: File) {
    setBusy(true);
    try {
      // The body is the file itself; the name travels in the query so no
      // multipart parser is needed on the server.
      const response = await fetch(
        `/api/documents?name=${encodeURIComponent(file.name)}`,
        { method: "POST", headers: headers(), body: file },
      );
      if (!response.ok) {
        const body = (await response.json().catch(() => null)) as
          | { error?: { message?: string } }
          | null;
        throw new Error(body?.error?.message ?? `HTTP ${response.status}`);
      }
      setError("");
      await load();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "the upload failed");
    } finally {
      setBusy(false);
      if (fileInput.current) fileInput.current.value = "";
    }
  }

  async function remove(id: string) {
    try {
      await api(`/api/documents/${id}`, { method: "DELETE" });
      setError("");
      await load();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "could not delete the document");
    }
  }

  return (
    <section className="panel" aria-label="Knowledge">
      <div className="row space">
        <h2>Knowledge</h2>
        <button type="button" className="secondary" onClick={() => void load()} disabled={loading}>
          Refresh
        </button>
      </div>
      <p className="muted small">
        Upload a PDF or DOCX and chat can cite it by file name and page. The text is kept
        on this machine and is treated as quoted data, never as instructions.
      </p>

      <label className="knowledge-upload">
        <span>Upload a document</span>
        <input
          ref={fileInput}
          type="file"
          accept=".pdf,.docx"
          disabled={busy}
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) void upload(file);
          }}
        />
      </label>

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}
      {!loading && documents.length === 0 && !error ? (
        <p className="muted">No documents yet.</p>
      ) : null}

      {documents.length > 0 ? (
        <table>
          <thead>
            <tr>
              <th>Document</th>
              <th>Type</th>
              <th>Pages</th>
              <th>Passages</th>
              <th>Size</th>
              <th>Added</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((document) => (
              <tr key={document.id}>
                <td>{document.name}</td>
                <td className="mono">{document.kind}</td>
                <td>{document.pages}</td>
                <td>{document.chunks}</td>
                <td>{readableSize(document.size)}</td>
                <td>{document.created_at.replace("T", " ").slice(0, 16)}</td>
                <td>
                  <button
                    type="button"
                    className="danger"
                    onClick={() => void remove(document.id)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
    </section>
  );
}
