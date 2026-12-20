import { expect, test } from "@playwright/test";

test("operator signs in, ingests telemetry, and switches to public portal", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("AirSense")).toBeVisible();
  await expect(page.getByText("Spatial Hotspot Map")).toBeVisible();
  await expect(page.getByText("AS-IND-01").first()).toBeVisible();

  await page.getByRole("button", { name: "Operator Sign In" }).click();
  await page.getByRole("button", { name: "Sign In" }).click();
  await expect(page.getByText(/Environmental Analyst/)).toBeVisible();

  await page.getByRole("button", { name: "Ingest Reading" }).click();
  await page.getByRole("button", { name: "Submit Telemetry" }).click();
  await expect(page.getByText(/Telemetry reading ingested/)).toBeVisible();

  await page.getByRole("button", { name: "Public Portal" }).click();
  await expect(page.getByText("Threshold Alerts")).not.toBeVisible();
});
