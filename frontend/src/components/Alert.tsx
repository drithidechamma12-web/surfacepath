export function Alert({
  tone = "error",
  children,
}: {
  tone?: "error" | "info";
  children: React.ReactNode;
}) {
  return <div className={`alert alert-${tone}`}>{children}</div>;
}
