import type { ChangeEvent } from "react";
import { useRef } from "react";

interface ProjectLogoProps {
  logoUrl: string | null;
  onChange: (dataUrl: string | null) => void;
}

// Small logos are stored inline (data URI). Keep them small.
const MAX_BYTES = 256 * 1024;

export function ProjectLogo({ logoUrl, onChange }: ProjectLogoProps) {
  const inputRef = useRef<HTMLInputElement>(null);

  function onFile(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = ""; // allow re-selecting the same file later
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      window.alert("Please choose an image file.");
      return;
    }
    if (file.size > MAX_BYTES) {
      window.alert("Logo must be under 256 KB.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => onChange(reader.result as string);
    reader.readAsDataURL(file);
  }

  return (
    <button
      type="button"
      className="project-logo"
      onClick={() => inputRef.current?.click()}
      title={logoUrl ? "Change project logo" : "Upload a project logo"}
      aria-label="Project logo"
    >
      {logoUrl ? (
        <img src={logoUrl} alt="Project logo" />
      ) : (
        <span className="project-logo__placeholder" />
      )}
      <input ref={inputRef} type="file" accept="image/*" hidden onChange={onFile} />
    </button>
  );
}
