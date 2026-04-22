import { useState, useEffect, useCallback, useRef } from "react";
import MatrixGrid from "./components/MatrixGrid";
import SourcePanel from "./components/SourcePanel";
import OutputStatus from "./components/OutputStatus";
import "./App.css";

const WS_URL = `ws://${location.host}/ws`;
const API = "";

export default function App() {
  const [state, setState] = useState(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef(null);

  // WebSocket connection
  useEffect(() => {
    const connect = () => {
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;
      ws.onopen = () => setConnected(true);
      ws.onclose = () => {
        setConnected(false);
        setTimeout(connect, 2000);
      };
      ws.onmessage = (e) => {
        const msg = JSON.parse(e.data);
        if (msg.type === "state_update") setState(msg.data);
      };
    };
    connect();
    return () => wsRef.current?.close();
  }, []);

  const api = useCallback(async (path, body) => {
    const res = await fetch(`${API}/api/${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return res.json();
  }, []);

  const handleToggleRoute = (source, channel) => {
    const current = state.routes[source] || [];
    const next = current.includes(channel)
      ? current.filter((c) => c !== channel)
      : [...current, channel];
    api("route", { source, channels: next });
  };

  const handleActivate = (source, active) => {
    api("activate", { source, active });
  };

  const handleClear = () => api("clear", {});

  const handleLabel = (kind, index, label) => {
    api("label", { kind, index, label });
  };

  if (!state) {
    return (
      <div className="loading">
        <div className="loading-dot" />
        <span>Connecting to Tally Controller…</span>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <div className="logo">TALLY<span>MATRIX</span></div>
          <div className={`conn-badge ${connected ? "conn-ok" : "conn-err"}`}>
            <span className="conn-dot" />
            {connected ? "LIVE" : "OFFLINE"}
          </div>
          {state.mock && <div className="mock-badge">MOCK MODE</div>}
        </div>
        <button className="btn-clear" onClick={handleClear}>
          ✕ CLEAR ALL
        </button>
      </header>

      <main className="app-body">
        <section className="panel panel-source">
          <h2 className="panel-title">SOURCES</h2>
          <SourcePanel
            numSources={state.num_sources}
            activeSources={state.active_sources}
            sourceLabels={state.source_labels}
            onActivate={handleActivate}
            onLabel={(i, l) => handleLabel("source", i, l)}
          />
        </section>

        <section className="panel panel-matrix">
          <h2 className="panel-title">ROUTING MATRIX</h2>
          <MatrixGrid
            numSources={state.num_sources}
            numOutputs={state.num_outputs}
            routes={state.routes}
            activeSources={state.active_sources}
            litOutputs={state.lit_outputs}
            sourceLabels={state.source_labels}
            outputLabels={state.output_labels}
            onToggle={handleToggleRoute}
          />
        </section>

        <section className="panel panel-output">
          <h2 className="panel-title">OUTPUT STATUS</h2>
          <OutputStatus
            numOutputs={state.num_outputs}
            litOutputs={state.lit_outputs}
            outputLabels={state.output_labels}
            onLabel={(i, l) => handleLabel("output", i, l)}
          />
        </section>
      </main>
    </div>
  );
}
