import type { Status } from '../types';
import { CYCLE_COLOR, STATUS_COLORS, STATUS_LABELS } from '../lib/theme';

const STATUSES: Status[] = ['live', 'public_api', 'dead'];

interface LegendProps {
  counts: Record<Status, number>;
}

export default function Legend({ counts }: LegendProps) {
  return (
    <div className="legend" aria-label="Graph legend">
      <ul className="legend-list">
        {STATUSES.map((s) => (
          <li key={s} className="legend-item">
            <span
              className="legend-swatch"
              style={{ backgroundColor: STATUS_COLORS[s] }}
            />
            {STATUS_LABELS[s]} ({counts[s]})
          </li>
        ))}
        <li className="legend-item">
          <span
            className="legend-swatch legend-swatch-cycle"
            style={{ borderColor: CYCLE_COLOR }}
          />
          in cycle
        </li>
      </ul>
      <div className="legend-note">Node size reflects fan_in</div>
    </div>
  );
}
