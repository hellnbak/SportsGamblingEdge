import { useEffect, useState } from "react";

const API_URL = "http://localhost:8000";
const formatPct = (v) => (v === null || v === undefined ? "-" : `${(v * 100).toFixed(1)}%`);
const formatMoney = (v) => (v === null || v === undefined ? "-" : `$${Number(v).toFixed(2)}`);
const formatNum = (v) => (v === null || v === undefined ? "-" : Number(v).toFixed(2));

export default function App() {
  const [sport, setSport] = useState("");
  const [tab, setTab] = useState("gameMarkets");
  const [opportunities, setOpportunities] = useState([]);
  const [gameMarkets, setGameMarkets] = useState([]);
  const [bestGameMarkets, setBestGameMarkets] = useState([]);
  const [playerProps, setPlayerProps] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [movement, setMovement] = useState([]);
  const [summary, setSummary] = useState(null);
  const [backtest, setBacktest] = useState(null);
  const [apiStatus, setApiStatus] = useState("checking");
  const [error, setError] = useState("");

  async function fetchJson(path) {
    const res = await fetch(`${API_URL}${path}`);
    if (!res.ok) throw new Error(`${path} returned ${res.status}: ${await res.text()}`);
    return await res.json();
  }
  const prefix = (s = sport) => (s ? `?sport=${s}` : "");
  const appendParam = (p, k, v) => (!p ? `?${k}=${v}` : `${p}&${k}=${v}`);

  async function loadAll(selectedSport = sport) {
    setError("");
    try {
      const p = prefix(selectedSport);
      const [health, oppRows, gameRows, bestRows, propRows, alertRows, moveRows, summaryData, backtestData] = await Promise.all([
        fetchJson("/health"),
        fetchJson(appendParam(p, "min_ev", "-999").replace("?", "/api/opportunities?")),
        fetchJson(`/api/game-markets${p}`),
        fetchJson(`/api/best-game-markets${p}`),
        fetchJson(`/api/player-props${p}`),
        fetchJson(`/api/alerts${p}`),
        fetchJson(`/api/line-movement${p}`),
        fetchJson("/api/summary"),
        fetchJson(`/api/backtest/summary${p}`),
      ]);
      setApiStatus(health.status || "ok");
      setOpportunities(oppRows); setGameMarkets(gameRows); setBestGameMarkets(bestRows); setPlayerProps(propRows); setAlerts(alertRows); setMovement(moveRows); setSummary(summaryData); setBacktest(backtestData);
    } catch (err) { setError(String(err)); }
  }
  useEffect(() => { loadAll(""); }, []);
  function changeSport(value) { setSport(value); loadAll(value); }

  return <div style={{ padding: 24, fontFamily: "Arial, sans-serif" }}>
    <h1>Sports Edge Local</h1>
    <p>Multi-sport betting analytics: game markets, sides, props, alerts, and backtesting.</p>
    <div style={{ marginBottom: 12 }}><strong>API Status:</strong> {apiStatus}</div>
    {error && <div style={{ marginBottom: 16, padding: 12, border: "1px solid red", color: "red" }}><strong>Error:</strong> {error}</div>}
    <div style={{ marginBottom: 16 }}><label>Sport: </label><select value={sport} onChange={(e) => changeSport(e.target.value)}><option value="">All</option><option value="nba">NBA</option><option value="nhl">NHL</option><option value="nfl">NFL</option><option value="mlb">MLB</option></select><button style={{ marginLeft: 12 }} onClick={() => loadAll(sport)}>Refresh</button></div>
    {summary && <div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}><Metric label="Predictions" value={summary.predictions} /><Metric label="Game Markets" value={summary.game_markets} /><Metric label="Player Props" value={summary.player_props} /><Metric label="Odds Snapshots" value={summary.odds_snapshots} /><Metric label="Results" value={summary.results} /><Metric label="Backtest ROI" value={backtest ? formatPct(backtest.roi) : "-"} /></div>}
    <div style={{ display: "flex", gap: 8, marginBottom: 16, flexWrap: "wrap" }}><TabButton active={tab === "gameMarkets"} onClick={() => setTab("gameMarkets")}>Game Markets / Sides</TabButton><TabButton active={tab === "bestGameMarkets"} onClick={() => setTab("bestGameMarkets")}>Best Sides</TabButton><TabButton active={tab === "playerProps"} onClick={() => setTab("playerProps")}>Player Props</TabButton><TabButton active={tab === "opportunities"} onClick={() => setTab("opportunities")}>All Opportunities</TabButton><TabButton active={tab === "alerts"} onClick={() => setTab("alerts")}>Alerts</TabButton><TabButton active={tab === "movement"} onClick={() => setTab("movement")}>Line Movement</TabButton><TabButton active={tab === "backtest"} onClick={() => setTab("backtest")}>Backtest</TabButton></div>
    {tab === "gameMarkets" && <OpportunityTable rows={gameMarkets} title="Game Markets / Sides" />}
    {tab === "bestGameMarkets" && <OpportunityTable rows={bestGameMarkets} title="Best Available Game Markets" />}
    {tab === "playerProps" && <OpportunityTable rows={playerProps} title="Player Props" />}
    {tab === "opportunities" && <OpportunityTable rows={opportunities} title="All Opportunities" />}
    {tab === "alerts" && <OpportunityTable rows={alerts} title="Alert Candidates" />}
    {tab === "movement" && <LineMovement rows={movement} />}
    {tab === "backtest" && <Backtest summary={backtest} />}
  </div>;
}
function Metric({ label, value }) { return <div style={{ border: "1px solid #ccc", borderRadius: 8, padding: 12, minWidth: 140 }}><div style={{ fontSize: 12, color: "#666" }}>{label}</div><div style={{ fontSize: 22, fontWeight: "bold" }}>{value}</div></div>; }
function TabButton({ active, children, onClick }) { return <button onClick={onClick} style={{ padding: "8px 12px", border: "1px solid #ccc", borderRadius: 6, background: active ? "#111" : "#fff", color: active ? "#fff" : "#111", cursor: "pointer" }}>{children}</button>; }
function OpportunityTable({ rows, title }) { return <><h2>{title}</h2><div style={{ marginBottom: 12 }}><strong>Rows loaded:</strong> {rows.length}</div><table border="1" cellPadding="8" cellSpacing="0" style={{ width: "100%", borderCollapse: "collapse" }}><thead><tr><th>Sport</th><th>Event</th><th>Type</th><th>Team/Player</th><th>Opponent</th><th>Market</th><th>Book</th><th>Selection</th><th>Line</th><th>Odds</th><th>Projection</th><th>Model Prob</th><th>No-Vig</th><th>Edge</th><th>EV / $100</th><th>Kelly</th><th>Confidence</th><th>Rec</th></tr></thead><tbody>{rows.length === 0 ? <tr><td colSpan="18" style={{ textAlign: "center", padding: 20 }}>No rows found.</td></tr> : rows.map((row) => <tr key={`${row.id}-${row.sportsbook}`}><td>{row.sport?.toUpperCase()}</td><td>{row.event_id}</td><td>{row.market_category}</td><td>{row.team || row.player_name || "-"}</td><td>{row.opponent || "-"}</td><td>{row.market}</td><td>{row.sportsbook}</td><td>{row.selection}</td><td>{row.line ?? "-"}</td><td>{row.odds_american}</td><td>{formatNum(row.projected_mean)}</td><td>{formatPct(row.model_probability)}</td><td>{formatPct(row.no_vig_probability)}</td><td>{formatPct(row.edge)}</td><td>{formatMoney(row.expected_value)}</td><td>{formatPct(row.kelly_fraction)}</td><td>{formatNum(row.confidence_score)}</td><td>{row.recommendation}</td></tr>)}</tbody></table></>; }
function LineMovement({ rows }) { return <><h2>Line Movement</h2><div style={{ marginBottom: 12 }}><strong>Snapshots loaded:</strong> {rows.length}</div><table border="1" cellPadding="8" cellSpacing="0" style={{ width: "100%", borderCollapse: "collapse" }}><thead><tr><th>Sport</th><th>Event</th><th>Market</th><th>Book</th><th>Team</th><th>Player</th><th>Selection</th><th>Line</th><th>Odds</th><th>No-Vig</th><th>Captured</th></tr></thead><tbody>{rows.map((row) => <tr key={row.id}><td>{row.sport?.toUpperCase()}</td><td>{row.event_id}</td><td>{row.market}</td><td>{row.sportsbook}</td><td>{row.team || "-"}</td><td>{row.player_name || "-"}</td><td>{row.selection}</td><td>{row.line ?? "-"}</td><td>{row.odds_american}</td><td>{formatPct(row.no_vig_probability)}</td><td>{new Date(row.captured_at).toLocaleString()}</td></tr>)}</tbody></table></>; }
function Backtest({ summary }) { if (!summary) return <div>No backtest data loaded.</div>; return <><h2>Backtest Summary</h2><div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}><Metric label="Bets" value={summary.bets} /><Metric label="Wins" value={summary.wins} /><Metric label="Losses" value={summary.losses} /><Metric label="Win Rate" value={formatPct(summary.win_rate)} /><Metric label="P/L" value={formatMoney(summary.profit_loss)} /><Metric label="ROI" value={formatPct(summary.roi)} /></div><h3>By Sport</h3><table border="1" cellPadding="8" cellSpacing="0" style={{ width: "100%", borderCollapse: "collapse" }}><thead><tr><th>Sport</th><th>Bets</th><th>Wins</th><th>Losses</th><th>Win Rate</th><th>P/L</th><th>ROI</th></tr></thead><tbody>{summary.by_sport.map((row) => <tr key={row.sport}><td>{row.sport.toUpperCase()}</td><td>{row.bets}</td><td>{row.wins}</td><td>{row.losses}</td><td>{formatPct(row.win_rate)}</td><td>{formatMoney(row.profit_loss)}</td><td>{formatPct(row.roi)}</td></tr>)}</tbody></table></>; }
