export function LoadingView() {
  return (
    <div className="status-view loading" role="status">
      Loading project data…
    </div>
  );
}

export function ErrorView({ message }: { message: string }) {
  return (
    <div className="status-view error" role="alert">
      <h2>Could not load project</h2>
      <p>{message}</p>
    </div>
  );
}
