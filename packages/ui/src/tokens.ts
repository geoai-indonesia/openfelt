/** TS mirror of the most-used design tokens, for inline styles / charts.
 * The CSS variables in tokens.css remain the source of truth for theming. */
export const tokens = {
  color: {
    accent: "var(--of-color-accent)",
    text: "var(--of-color-text)",
    textMuted: "var(--of-color-text-muted)",
    border: "var(--of-color-border)",
    surface: "var(--of-color-surface)",
  },
  presence: [
    "var(--of-presence-1)",
    "var(--of-presence-2)",
    "var(--of-presence-3)",
    "var(--of-presence-4)",
    "var(--of-presence-5)",
  ],
  radius: { sm: "var(--of-radius-sm)", md: "var(--of-radius-md)", lg: "var(--of-radius-lg)" },
} as const;
