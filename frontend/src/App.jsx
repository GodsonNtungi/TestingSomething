import { useEffect, useState } from "react";

export default function App() {
  const [health, setHealth] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("/api/health/")
      .then((r) => r.json())
      .then(setHealth)
      .catch(() => setHealth({ ok: false }));
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setResponse(null);
    setError(null);
    const form = new FormData(e.target);
    try {
      const res = await fetch("/api/create-ad/", {
        method: "POST",
        body: form,
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data.error || "Request failed");
        setResponse(data.plan ? { plan: data.plan } : null);
      } else {
        setResponse(data);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="container">
      <h1>AI Meta Ad Agent</h1>
      <p className="subtitle">
        Upload an ad, describe your target audience, and the AI picks the
        Meta settings and posts it live.
        {health && (
          <>
            {health.mock_mode && (
              <span className="status-pill pill-warn">Mock mode</span>
            )}
            <span
              className={`status-pill ${
                health.openai_ready ? "pill-on" : "pill-off"
              }`}
            >
              OpenAI {health.openai_ready ? "ready" : "missing"}
            </span>
            <span
              className={`status-pill ${
                health.meta_ready ? "pill-on" : "pill-off"
              }`}
            >
              Meta {health.meta_ready ? "ready" : "missing"}
            </span>
          </>
        )}
      </p>

      {health?.mock_mode ? (
        <div className="alert alert-warn">
          <strong>Mock mode is on.</strong> No real ads are posted and no
          OpenAI calls are made. Set <code>MOCK_MODE=False</code> and add
          the API keys to go live.
        </div>
      ) : (
        <div className="alert alert-warn">
          Heads up: ads are created with status <strong>ACTIVE</strong> and
          will start spending immediately.
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}

      <form onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="image">Ad image</label>
          <input
            id="image"
            name="image"
            type="file"
            accept="image/*"
            required
          />
        </div>
        <div className="field">
          <label htmlFor="headline">Headline</label>
          <input id="headline" name="headline" type="text" required />
        </div>
        <div className="field">
          <label htmlFor="primary_text">Primary text</label>
          <textarea id="primary_text" name="primary_text" required />
        </div>
        <div className="field">
          <label htmlFor="link_url">Destination URL</label>
          <input
            id="link_url"
            name="link_url"
            type="url"
            placeholder="https://your-site.com/product"
            required
          />
        </div>
        <div className="row">
          <div className="field">
            <label htmlFor="daily_budget">Daily budget (USD)</label>
            <input
              id="daily_budget"
              name="daily_budget"
              type="number"
              min="1"
              step="0.01"
              required
            />
          </div>
        </div>
        <div className="field">
          <label htmlFor="target">Target audience (plain English)</label>
          <textarea
            id="target"
            name="target"
            placeholder="e.g. Women 25-40 in Dar es Salaam interested in natural skincare"
            required
          />
        </div>
        <button type="submit" disabled={submitting}>
          {submitting ? "Posting ad…" : "Post ad"}
        </button>
      </form>

      {response?.result && (
        <div className="alert alert-success" style={{ marginTop: 24 }}>
          {response.result.mocked ? "Mock ad created" : "Ad created"}. ID:{" "}
          {response.result.ad_id}
          {!response.result.mocked && response.result.ad_account_id && (
            <>
              {" — "}
              <a
                href={`https://adsmanager.facebook.com/adsmanager/manage/ads?act=${response.result.ad_account_id.replace(
                  "act_",
                  ""
                )}&selected_ad_ids=${response.result.ad_id}`}
                target="_blank"
                rel="noreferrer"
              >
                open in Ads Manager
              </a>
            </>
          )}
        </div>
      )}

      {response?.plan && (
        <>
          <h3>AI plan</h3>
          <pre>{JSON.stringify(response.plan, null, 2)}</pre>
        </>
      )}
      {response?.result && (
        <>
          <h3>Meta response</h3>
          <pre>{JSON.stringify(response.result, null, 2)}</pre>
        </>
      )}
    </div>
  );
}
