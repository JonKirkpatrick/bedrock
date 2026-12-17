"""Small frontend transport layer for the local application API."""

export async function getHealth() {
  const response = await fetch("/api/health");
  if (!response.ok) {
    throw new Error("Health check failed: HTTP " + response.status);
  }
  return response.json();
}
