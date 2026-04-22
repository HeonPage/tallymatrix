"""
Tally Matrix Engine

Manages N sources × M output channels.
- Each source can be routed to any subset of output channels
- Multiple sources can be active simultaneously
- Output = union of all channels mapped to active sources
"""

from typing import Optional


class TallyMatrix:
    def __init__(self, num_sources: int = 8, num_outputs: int = 16):
        self.num_sources = num_sources
        self.num_outputs = num_outputs

        # routing table: source_index → set of output channels
        self.matrix: dict[int, list[int]] = {i: [] for i in range(num_sources)}

        # currently active (live) sources
        self.active: set[int] = set()

        # human-readable labels
        self.source_labels: dict[int, str] = {i: f"CAM {i+1}" for i in range(num_sources)}
        self.output_labels: dict[int, str] = {i: f"OUT {i+1}" for i in range(num_outputs)}

    # ── Routing ──────────────────────────────────────────────────────────────

    def route(self, source: int, channels: list[int]):
        """Assign output channels to a source."""
        self._validate_source(source)
        valid = [ch for ch in channels if 0 <= ch < self.num_outputs]
        self.matrix[source] = sorted(set(valid))

    def toggle_route(self, source: int, channel: int):
        """Toggle a single source→channel assignment."""
        self._validate_source(source)
        current = set(self.matrix.get(source, []))
        if channel in current:
            current.discard(channel)
        else:
            current.add(channel)
        self.matrix[source] = sorted(current)

    # ── Source Activation ─────────────────────────────────────────────────

    def activate(self, source: int):
        self._validate_source(source)
        self.active.add(source)

    def deactivate(self, source: int):
        self._validate_source(source)
        self.active.discard(source)

    def set_exclusive(self, source: int):
        """Activate one source and deactivate all others."""
        self._validate_source(source)
        self.active = {source}

    def clear(self):
        """Deactivate all sources (all outputs off)."""
        self.active.clear()

    # ── Output Computation ────────────────────────────────────────────────

    def compute_output(self) -> set[int]:
        """Return set of output channels that should be ON."""
        lit: set[int] = set()
        for src in self.active:
            lit.update(self.matrix.get(src, []))
        return lit

    def compute_output_states(self) -> list[bool]:
        """Return list[bool] of length num_outputs for hardware write."""
        lit = self.compute_output()
        return [ch in lit for ch in range(self.num_outputs)]

    # ── Labels ────────────────────────────────────────────────────────────

    def set_source_label(self, source: int, label: str):
        self._validate_source(source)
        self.source_labels[source] = label

    def set_output_label(self, channel: int, label: str):
        if not (0 <= channel < self.num_outputs):
            raise ValueError(f"Output channel {channel} out of range")
        self.output_labels[channel] = label

    # ── Serialization ─────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "num_sources": self.num_sources,
            "num_outputs": self.num_outputs,
            "routes": {str(k): v for k, v in self.matrix.items()},
            "active_sources": list(self.active),
            "lit_outputs": list(self.compute_output()),
            "source_labels": {str(k): v for k, v in self.source_labels.items()},
            "output_labels": {str(k): v for k, v in self.output_labels.items()},
        }

    def load_dict(self, data: dict):
        """Restore state from a saved dict."""
        self.matrix = {int(k): v for k, v in data.get("routes", {}).items()}
        self.active = set(data.get("active_sources", []))
        self.source_labels = {int(k): v for k, v in data.get("source_labels", {}).items()}
        self.output_labels = {int(k): v for k, v in data.get("output_labels", {}).items()}

    # ── Internal ──────────────────────────────────────────────────────────

    def _validate_source(self, source: int):
        if not (0 <= source < self.num_sources):
            raise ValueError(f"Source {source} out of range (0–{self.num_sources-1})")
