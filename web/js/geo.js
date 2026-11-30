// Spherical Albers equal-area projection, mirroring pipeline/core/geo.py.
// Inputs are longitude/latitude degrees; outputs are map km with y down.
export const EARTH_RADIUS_KM = 6371.0088;

export function makeProjection({ min_x, max_y, margin, lat1 = 29.5, lat2 = 45.5, lat0 = 37.5, lon0 = -96 }) {
  const rad = Math.PI / 180;
  const p1 = lat1 * rad, p2 = lat2 * rad, p0 = lat0 * rad, l0 = lon0 * rad;
  const n = (Math.sin(p1) + Math.sin(p2)) / 2;
  const c = Math.cos(p1) ** 2 + 2 * n * Math.sin(p1);
  const rho0 = EARTH_RADIUS_KM * Math.sqrt(c - 2 * n * Math.sin(p0)) / n;
  const raw = (lon, lat) => {
    const rho = EARTH_RADIUS_KM * Math.sqrt(c - 2 * n * Math.sin(lat * rad)) / n;
    const theta = n * (lon * rad - l0);
    return [rho * Math.sin(theta), rho0 - rho * Math.cos(theta)];
  };
  const project = (lon, lat) => {
    const [x, y] = raw(lon, lat);
    return [x - min_x + margin, max_y - y + margin];
  };
  project.inverse = (x, y) => {
    const rx = x + min_x - margin, ry = max_y + margin - y;
    const rho = Math.hypot(rx, rho0 - ry);
    const theta = Math.atan2(rx, rho0 - ry);
    const s = (c - (rho * n / EARTH_RADIUS_KM) ** 2) / (2 * n);
    return [(l0 + theta / n) / rad, Math.asin(Math.max(-1, Math.min(1, s))) / rad];
  };
  return project;
}
