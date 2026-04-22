import { useState } from "react";

export default function SourcePanel({ numSources, activeSources, sourceLabels, onActivate, onLabel }) {
  const [editing, setEditing] = useState(null);
  const [draft, setDraft] = useState("");

  const startEdit = (i) => {
    setEditing(i);
    setDraft(sourceLabels[i] ?? `CAM ${i + 1}`);
  };

  const commitEdit = (i) => {
    if (draft.trim()) onLabel(i, draft.trim());
    setEditing(null);
  };

  return (
    <div className="source-list">
      {Array.from({ length: numSources }, (_, i) => {
        const active = activeSources.includes(i);
        return (
          <div key={i} className={`source-row ${active ? "source-active" : ""}`}>
            <button
              className={`source-btn ${active ? "source-btn-on" : "source-btn-off"}`}
              onClick={() => onActivate(i, !active)}
            >
              <span className="source-tally" />
              {editing === i ? (
                <input
                  className="source-label-input"
                  value={draft}
                  autoFocus
                  onChange={(e) => setDraft(e.target.value)}
                  onBlur={() => commitEdit(i)}
                  onKeyDown={(e) => e.key === "Enter" && commitEdit(i)}
                  onClick={(e) => e.stopPropagation()}
                />
              ) : (
                <span
                  className="source-label"
                  onDoubleClick={(e) => { e.stopPropagation(); startEdit(i); }}
                >
                  {sourceLabels[i] ?? `CAM ${i + 1}`}
                </span>
              )}
              <span className={`source-status-text ${active ? "on" : "off"}`}>
                {active ? "ON AIR" : "STANDBY"}
              </span>
            </button>
          </div>
        );
      })}
      <p className="hint-text">더블클릭으로 레이블 편집</p>
    </div>
  );
}
