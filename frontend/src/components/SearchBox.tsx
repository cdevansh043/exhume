import { useMemo, useState } from 'react';
import type { KeyboardEvent } from 'react';
import type { FunctionRecord } from '../types';
import { searchFunctions } from '../lib/search';

interface Props {
  functions: FunctionRecord[];
  onPick: (fn: FunctionRecord) => void;
}

export function SearchBox({ functions, onPick }: Props) {
  const [query, setQuery] = useState('');
  const results = useMemo(() => searchFunctions(functions, query), [functions, query]);
  const hasQuery = query.trim() !== '';

  const onKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && results.length > 0) onPick(results[0]);
  };

  return (
    <div className="search-box">
      <input
        type="text"
        value={query}
        placeholder="Search functions…"
        aria-label="Search functions"
        onChange={(e) => setQuery(e.target.value)}
        onKeyDown={onKeyDown}
      />
      {hasQuery && results.length === 0 && <div className="search-empty">No matches</div>}
      {results.length > 0 && (
        <ul className="search-results">
          {results.map((fn) => (
            <li key={fn.id}>
              <button type="button" className="search-result" onClick={() => onPick(fn)}>
                <span className="search-result-name">{fn.name}</span>
                <span className="search-result-file">{fn.file}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
