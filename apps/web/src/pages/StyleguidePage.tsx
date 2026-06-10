import { Avatar, Button, Card, FormField, Panel, Spinner, TextInput } from "@openfelt/ui";

const SWATCHES: Array<[string, string]> = [
  ["Accent", "var(--of-color-accent)"],
  ["Text", "var(--of-color-text)"],
  ["Muted", "var(--of-color-text-muted)"],
  ["Border", "var(--of-color-border-strong)"],
  ["Danger", "var(--of-color-danger)"],
  ["Success", "var(--of-color-success)"],
];

export function StyleguidePage() {
  return (
    <div className="styleguide">
      <h1 style={{ fontSize: "var(--of-text-2xl)", marginBottom: 24 }}>OpenFelt styleguide</h1>
      <p className="subtle" style={{ marginTop: -16, marginBottom: 32 }}>
        Design system foundation (OF-S1-4) — tokens and base components.
      </p>

      <section className="sg-section">
        <h2>Color</h2>
        <div className="sg-grid" style={{ marginTop: 12 }}>
          {SWATCHES.map(([name, value]) => (
            <div key={name}>
              <div className="sg-swatch" style={{ background: value }} />
              <div className="subtle" style={{ marginTop: 6 }}>
                {name}
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="sg-section">
        <h2>Buttons</h2>
        <div className="row" style={{ marginTop: 12, flexWrap: "wrap" }}>
          <Button>Primary</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="ghost">Ghost</Button>
          <Button variant="danger">Danger</Button>
          <Button disabled>Disabled</Button>
        </div>
      </section>

      <section className="sg-section">
        <h2>Inputs</h2>
        <div style={{ maxWidth: 320, marginTop: 12 }}>
          <FormField label="Email" hint="We never share it.">
            <TextInput placeholder="you@example.com" />
          </FormField>
        </div>
      </section>

      <section className="sg-section">
        <h2>Surfaces</h2>
        <div className="row" style={{ marginTop: 12 }}>
          <Panel style={{ padding: 16, width: 200 }}>Floating panel</Panel>
          <Card style={{ padding: 16, width: 200 }}>Card surface</Card>
        </div>
      </section>

      <section className="sg-section">
        <h2>Misc</h2>
        <div className="row" style={{ marginTop: 12 }}>
          <Avatar name="Maya Analyst" />
          <Avatar name="Diego GIS" />
          <Spinner />
        </div>
      </section>
    </div>
  );
}
