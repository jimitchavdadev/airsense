import { fireEvent, render, screen } from "@testing-library/react";
import { vi } from "vitest";
import { AlertsPanel } from "../components/AlertsPanel";

test("displays alerts and fires acknowledge/resolve callbacks", () => {
  const onAck = vi.fn();
  const onRes = vi.fn();
  render(
    <AlertsPanel
      alerts={[
        {
          id: 42,
          station_id: 1,
          station_code: "AS-IND-01",
          station_name: "Harbor",
          metric: "aqi",
          measured_value: 175,
          threshold_value: 151,
          severity: "high",
          status: "open",
          message: "AS-IND-01 AQI=175 exceeded threshold 151.0",
          triggered_at: new Date().toISOString(),
          acknowledged_by: null,
        },
      ]}
      canAct={true}
      onAcknowledge={onAck}
      onResolve={onRes}
    />
  );

  fireEvent.click(screen.getByRole("button", { name: "Acknowledge" }));
  expect(onAck).toHaveBeenCalledWith(42);
  fireEvent.click(screen.getByRole("button", { name: "Resolve" }));
  expect(onRes).toHaveBeenCalledWith(42);
});
