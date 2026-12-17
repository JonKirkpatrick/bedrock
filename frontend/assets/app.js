import { getHealth } from "./api.js";

const status = document.querySelector("#backend-status");

try {
  const health = await getHealth();
  status.textContent = "Local service: " + health.status;
} catch (error) {
  console.error(error);
  status.textContent = "The local service could not be reached.";
}
