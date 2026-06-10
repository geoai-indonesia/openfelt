export function Spinner({ label = "Loading" }: { label?: string }) {
  return <span className="of-spinner" role="status" aria-label={label} />;
}
