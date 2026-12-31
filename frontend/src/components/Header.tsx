import type { Meta } from '../types';

interface HeaderProps {
  meta: Meta;
}

export function Header({ meta }: HeaderProps) {
  return (
    <header className="app-header">
      <h1 className="app-title">{meta.project}</h1>
      <span className="app-stats">
        {meta.files} files · {meta.functions} functions
      </span>
    </header>
  );
}
