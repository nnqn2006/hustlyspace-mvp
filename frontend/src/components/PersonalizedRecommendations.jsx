import React, { useEffect, useState } from "react";
import { AlertCircle, ArrowUpRight, ChevronDown, Info, LoaderCircle, Sparkles } from "lucide-react";
import { fetchMatchingRecommendations } from "../api/matching";

function ScoreBar({ value }) {
  const safeValue = Math.max(0, Math.min(100, Number(value) || 0));
  return <div className="api-match-progress" aria-label={`Match score ${safeValue.toFixed(1)} out of 100`}><i style={{ width: `${safeValue}%` }} /></div>;
}

function SkillList({ title, items, emptyText }) {
  return <div className="api-match-skill-group">
    <b>{title}</b>
    {items?.length ? <div className="api-match-tags">{items.map((item) => <span key={item.skill_id}>{item.skill_name}{item.self_assessed_level ? ` · Level ${item.self_assessed_level}/5` : ""}</span>)}</div> : <small>{emptyText}</small>}
  </div>;
}

export default function PersonalizedRecommendations() {
  const [payload, setPayload] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    fetchMatchingRecommendations({ signal: controller.signal })
      .then((result) => setPayload(result))
      .catch((err) => {
        if (err.name !== "AbortError") setError(err.message || "Could not load matching recommendations.");
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);

  return <section className="api-recommendations panel" aria-labelledby="api-recommendations-title">
    <div className="api-recommendations-heading">
      <div>
        <div className="section-kicker">PERSONALIZED COMPETITION MATCHING</div>
        <h2 id="api-recommendations-title"><Sparkles size={19} /> Recommended for your profile</h2>
        <p>Live results from the Hustlyspace matching API, using approved taxonomy mappings.</p>
      </div>
      <span className="api-connection-label"><i /> Backend connected</span>
    </div>

    {loading && <div className="api-state"><LoaderCircle className="api-spin" size={18} /> Loading your recommendations…</div>}
    {!loading && error && <div className="api-state api-error"><AlertCircle size={18} /><div><b>Could not load personalized recommendations</b><span>{error}</span><small>Check that FastAPI is running and that frontend/.env.local contains the correct VITE_API_BASE_URL and VITE_DEV_USER_ID.</small></div></div>}
    {!loading && !error && payload && <>
      <div className="api-recommendations-summary">
        <b>{payload.recommendations?.length || 0} recommendations</b>
        <span>Algorithm {payload.algorithm_version} · {payload.total_competitions_considered} competitions considered</span>
      </div>
      <div className="api-recommendation-list">
        {(payload.recommendations || []).map((item, index) => (
          <article className="api-recommendation-card" key={item.competition_slug}>
            <div className="api-recommendation-topline">
              <span className="api-rank">#{index + 1}</span>
              <div className="api-recommendation-title"><h3>{item.competition_name}</h3><small>{item.competition_slug}</small></div>
              <div className="api-score"><b>{item.match_score == null ? "—" : Number(item.match_score).toFixed(1)}</b><small>Match / 100</small></div>
            </div>
            {item.match_score != null && <ScoreBar value={item.match_score} />}
            <div className="api-recommendation-meta">
              <span>Scoring coverage: <b>{Number(item.data_coverage_percent).toFixed(0)}%</b></span>
              <span>Evidence coverage: <b>{item.evidence_coverage_percent == null ? "N/A" : `${Number(item.evidence_coverage_percent).toFixed(0)}%`}</b></span>
              <span className={`api-confidence ${item.confidence_level || "low"}`}>{item.confidence_level || "unknown"} confidence</span>
              <span className="api-eligibility">Eligibility: {String(item.eligibility_status || "unknown").replaceAll("_", " ")}</span>
            </div>
            {item.confidence_note && <p className="api-confidence-note"><Info size={13} />{item.confidence_note}</p>}
            <details className="api-recommendation-details">
              <summary>Why this recommendation? <ChevronDown size={14} /></summary>
              <div className="api-details-grid">
                <SkillList title="Matched skills" items={item.matched_skills} emptyText="No mapped skills matched your profile." />
                <SkillList title="Related skill gaps" items={item.related_skill_gaps} emptyText="No related skill gaps identified from approved mappings." />
              </div>
              {item.explanation?.length > 0 && <ul>{item.explanation.map((line, i) => <li key={i}>{line}</li>)}</ul>}
              {item.limitations?.length > 0 && <div className="api-limitations"><b>Interpretation notes</b><ul>{item.limitations.map((line, i) => <li key={i}>{line}</li>)}</ul></div>}
            </details>
            <div className="api-recommendation-actions">
              <span>This is a relevance score, not an admission or winning probability.</span>
              {item.official_url && <a href={item.official_url} target="_blank" rel="noreferrer">Official website <ArrowUpRight size={13} /></a>}
            </div>
          </article>
        ))}
      </div>
      <p className="api-methodology-note">{payload.methodology_notes?.[0] || "Recommendations are heuristic and should be checked against current organizer rules."}</p>
    </>}
  </section>;
}
