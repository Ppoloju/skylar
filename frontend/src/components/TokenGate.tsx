import { useState } from "react";

import { setToken, skipAuthentication } from "../api/client";

interface Props {
  onReady: () => void;
}

/** The API refuses data routes without its token; the page itself stays public. */
export function TokenGate({ onReady }: Props) {
  const [value, setValue] = useState("");
  const [error, setError] = useState("");

  return (
    <main className="gate">
      <h1>SKYLAR</h1>
      <p className="muted">
        Paste the <code>SKYLAR_ACCESS_TOKEN</code> from your <code>.env</code>, or a
        device token from <code>scripts/devices.py</code>. It is kept in this browser
        session only.
      </p>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          const token = value.trim();
          if (!token) {
            setError("Enter the token first.");
            return;
          }
          setToken(token);
          onReady();
        }}
      >
        <label htmlFor="token">Access token</label>
        <input
          id="token"
          type="password"
          autoComplete="off"
          value={value}
          onChange={(event) => setValue(event.target.value)}
        />
        {error ? <p className="error">{error}</p> : null}
        <button type="submit">Open SKYLAR</button>
      </form>
      <button
        className="link"
        type="button"
        onClick={() => {
          skipAuthentication();
          onReady();
        }}
      >
        Continue without a token (only if the API allows it)
      </button>
    </main>
  );
}
