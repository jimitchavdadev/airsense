import { render, screen } from "@testing-library/react";
import { AqiSummaryBar } from "../components/AqiSummaryBar";
import type { NetworkOverview } from "../types/airsense";

const mockOverview: NetworkOverview = {
  total_stations: 6,
  active_stations: 6,
  flagged_readings_24h: 2,
  open_alerts: 1,
  network_avg_aqi: 94.5,
  max_aqi: 168,
  worst_zone: "Industrial East",
  stations: [],
  hotspots: [
    {
      cluster_id: "hs-1",
      zone: "Industrial East",
      center_lat: 37.77,
      center_lon: -122.39,
      radius_km: 2.1,
      station_count: 2,
      station_codes: ["AS-IND-01", "AS-IND-02"],
      max_aqi: 168,
      avg_aqi: 155,
      severity: "high",
    },
  ],
};

test("renders network summary cards", () => {
  render(<AqiSummaryBar overview={mockOverview} />);
  expect(screen.getByText("94.5")).toBeInTheDocument();
  expect(screen.getByText("6/6")).toBeInTheDocument();
  expect(screen.getByText(/2 QA flags/)).toBeInTheDocument();
});
