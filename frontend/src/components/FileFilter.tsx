interface FileFilterProps {
  files: string[];
  value: string | null;
  onChange: (value: string | null) => void;
}

const ALL = '';

export function FileFilter({ files, value, onChange }: FileFilterProps) {
  return (
    <select
      className="file-filter"
      aria-label="Filter by file"
      value={value ?? ALL}
      onChange={(e) => onChange(e.target.value === ALL ? null : e.target.value)}
    >
      <option value={ALL}>All files</option>
      {files.map((f) => (
        <option key={f} value={f}>
          {f}
        </option>
      ))}
    </select>
  );
}
