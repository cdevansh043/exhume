import type { FunctionRecord } from '../types';

interface FunctionTableProps {
  title: string;
  fns: FunctionRecord[];
  onPick: (fn: FunctionRecord) => void;
}

export function FunctionTable({ title, fns, onPick }: FunctionTableProps) {
  return (
    <section className="function-table">
      <h2>
        {title} ({fns.length})
      </h2>
      {fns.length === 0 ? (
        <p className="empty-state">No {title} functions.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>File</th>
              <th>Lines</th>
              <th>Complexity</th>
            </tr>
          </thead>
          <tbody>
            {fns.map((fn) => (
              <tr key={fn.id} className="clickable-row" onClick={() => onPick(fn)}>
                <td>{fn.name}</td>
                <td>{fn.file}</td>
                <td>
                  {fn.start_line}–{fn.end_line}
                </td>
                <td>{fn.complexity}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
