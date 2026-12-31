import { useMemo, useState } from 'react';
import type { Hotspot, HotspotKey, SortState } from '../types';
import { DEFAULT_SORT, nextSort, sortRows } from '../lib/sort';

interface Props {
  hotspots: Hotspot[];
  onPickFile: (file: string) => void;
}

const COLUMNS: HotspotKey[] = ['file', 'churn', 'max_complexity', 'score'];

export default function HotspotsTab({ hotspots, onPickFile }: Props) {
  const [sort, setSort] = useState<SortState>(DEFAULT_SORT);
  const rows = useMemo(() => sortRows(hotspots, sort), [hotspots, sort]);

  if (hotspots.length === 0) {
    return <p className="empty-state">No hotspots found.</p>;
  }

  return (
    <table className="hotspots-table">
      <thead>
        <tr>
          {COLUMNS.map((key) => (
            <th
              key={key}
              className={key === 'file' ? undefined : 'num'}
              onClick={() => setSort((s) => nextSort(s, key))}
              aria-sort={
                sort.key === key
                  ? sort.dir === 'asc'
                    ? 'ascending'
                    : 'descending'
                  : 'none'
              }
            >
              {key}
              {sort.key === key && (
                <span className="sort-arrow">{sort.dir === 'asc' ? ' ▲' : ' ▼'}</span>
              )}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((h) => (
          <tr key={h.file} onClick={() => onPickFile(h.file)}>
            <td>{h.file}</td>
            <td className="num">{h.churn}</td>
            <td className="num">{h.max_complexity}</td>
            <td className="num">{h.score}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
