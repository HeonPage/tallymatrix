import { useState } from "react";

export default function OutputStatus({ numOutputs, litOutputs, outputLabels, onLabel }) {
  const [editing, setEditing] = useState(null);
  const [draft, setDraft] = useState("");

  const startEdit = (i) => {
    setEditing(i);
    setDraft(outputLabels[i] ?? `OUT ${i + 1}`);
  };

  const commitEdit = (i) => {
    if (draft.trim()) onLabel(i, draft.trim());
    setEditing(null);
  };

  return (
    <div className="output-grid">
      {Array.from({ length: numOutputs }, (_, i) => {
        const lit = litOutputs.includes(i);
        return (
          <div key={i} className={`output-card ${lit ? "output-lit" : ""}`}>
            <div className={`output-lamp ${lit ? "lamp-on" : "lamp-off"}`} />
            <div className="output-ch">CH {i + 1}</div>
            {editing === i ? (
              <input
                className="output-label-input"
                value={draft}
                autoFocus
                onChange={(e) => setDraft(e.target.value)}
                onBlur={() => commitEdit(i)}
                onKeyDown={(e) => e.key === "Enter" && commitEdit(i)}
              />
            ) : (
              <div
                className="output-label"
                onDoubleClick={() => startEdit(i)}
              >
                {outputLabels[i] ?? `OUT ${i + 1}`}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
