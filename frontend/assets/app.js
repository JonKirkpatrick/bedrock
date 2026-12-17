const status = document.querySelector("#backend-status");

async function getHealth() {
  const response = await fetch("/api/health");
  if (!response.ok) {
    throw new Error("Health check failed: HTTP " + response.status);
  }
  return response.json();
}

try {
  const health = await getHealth();
  status.textContent = "Local service: " + health.status;
} catch (error) {
  console.error(error);
  status.textContent = "The local service could not be reached.";
}
