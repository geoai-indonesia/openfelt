interface AvatarProps {
  name: string;
  src?: string | null;
  size?: number;
}

function initials(name: string): string {
  return name
    .split(/\s+/)
    .map((part) => part[0] ?? "")
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export function Avatar({ name, src, size = 32 }: AvatarProps) {
  const dimension = { width: size, height: size };
  if (src) {
    return <img className="of-avatar" src={src} alt={name} style={dimension} />;
  }
  return (
    <span
      className="of-avatar of-avatar--initials"
      style={{ ...dimension, fontSize: Math.round(size * 0.4) }}
      aria-label={name}
    >
      {initials(name)}
    </span>
  );
}
