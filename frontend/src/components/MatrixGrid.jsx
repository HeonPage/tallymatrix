export default function MatrixGrid({
  numSources, numOutputs, routes, activeSources,
  litOutputs, sourceLabels, outputLabels, onToggle,
}) {
  return (
    <div className="matrix-wrap">
      <table className="matrix-table">
        <thead>
          <tr>
            <th className="matrix-corner">SRC ╲ OUT</th>
            {Array.from({ length: numOutputs }, (_, ch) => (
              <th
                key={ch}
                className={`matrix-col-head ${litOutputs.includes(ch) ? "col-lit" : ""}`}
              >
                <span className="col-label">{outputLabels[ch] ?? `O${ch + 1}`}</span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {Array.from({ length: numSources }, (_, src) => {
            const routed = routes[src] || [];
            const isActive = activeSources.includes(src);
            return (
              <tr key={src} className={isActive ? "row-active" : ""}>
                <td className="matrix-row-head">
                  <span className={`src-indicator ${isActive ? "src-on" : ""}`} />
                  {sourceLabels[src] ?? `S${src + 1}`}
                </td>
                {Array.from({ length: numOutputs }, (_, ch) => {
                  const isRouted = routed.includes(ch);
                  const isLit = isActive && isRouted;
                  return (
                    <td key={ch} className="matrix-cell">
                      <button
                        className={`cell-btn ${isRouted ? "cell-routed" : ""} ${isLit ? "cell-lit" : ""}`}
                        onClick={() => onToggle(src, ch)}
                        title={`${sourceLabels[src]} → ${outputLabels[ch]}`}
                      >
                        {isRouted ? (isLit ? "●" : "○") : ""}
                      </button>
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
