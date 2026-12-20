import { fireEvent, render, screen } from "@testing-library/react";
import { vi } from "vitest";
import { HotspotMap } from "../components/HotspotMap";

test("renders station markers and handles click selection", () => {
  const onSelect = vi.fn();
  render(
    <HotspotMap
      stations={[
        {
          station_id: 1,
          code: "AS-IND-01",
          name: "Harbor Gate",
          zone: "Industrial East",
          latitude: 37.76,
          longitude: -122.39,
          status: "active",
          latest_aqi: 162,
          aqi_category: "Unhealthy",
          dominant_pollutant: "pm25",
          pm25: 75,
          pm10: 112,
          no2: 40,
          quality_flag: "VALID",
          last_recorded_at: null,
        },
      ]}
      hotspots={[]}
      selectedCode={null}
      onSelectStation={onSelect}
    />
  );

  const btn = screen.getByRole("button", { name: /Select station AS-IND-01/ });
  fireEvent.click(btn);
  expect(onSelect).toHaveBeenCalledWith("AS-IND-01");
});
