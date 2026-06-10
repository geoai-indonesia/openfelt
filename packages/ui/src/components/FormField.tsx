import type { ReactNode } from "react";

interface FormFieldProps {
  label: string;
  htmlFor?: string;
  hint?: string;
  children: ReactNode;
}

export function FormField({ label, htmlFor, hint, children }: FormFieldProps) {
  return (
    <label className="of-field" htmlFor={htmlFor}>
      <span className="of-field__label">{label}</span>
      {children}
      {hint ? <span className="of-field__hint">{hint}</span> : null}
    </label>
  );
}
