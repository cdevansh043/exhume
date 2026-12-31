import type { FunctionRecord } from '../types';

interface FunctionLinkProps {
  fn: FunctionRecord;
  onClick: (fn: FunctionRecord) => void;
}

export function FunctionLink({ fn, onClick }: FunctionLinkProps) {
  return (
    <button type="button" className="function-link" title={fn.file} onClick={() => onClick(fn)}>
      {fn.name}
    </button>
  );
}
