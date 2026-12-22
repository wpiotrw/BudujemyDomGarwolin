// Położenie słońca w Garwolinie (51,881° N, 21,633° E) – uproszczony algorytm NOAA, dokładność ok. 0,1–0,3°.
const SZ = 51.8808, DL = 21.6331, R = Math.PI / 180;
export const DNI = { lato: { m: 6, d: 21, utc: 2, n: '21 czerwca' }, rownonoc: { m: 3, d: 21, utc: 1, n: '21 marca' }, zima: { m: 12, d: 21, utc: 1, n: '21 grudnia' } };
export function slonce(dzien, godz) { // godz: czas zegarowy, np. 13,5
  const { m, d, utc } = DNI[dzien], jd = Date.UTC(2027, m - 1, d) / 864e5 + 2440587.5 + (godz - utc) / 24, T = (jd - 2451545) / 36525;
  const L = (280.46646 + T * 36000.76983) % 360, M = (357.52911 + T * 35999.05029) * R, e = .016708634 - T * .000042037;
  const C = Math.sin(M) * (1.914602 - T * .004817) + Math.sin(2 * M) * .019993 + Math.sin(3 * M) * .000289, l = (L + C - .00569 - .00478 * Math.sin((125.04 - 1934.136 * T) * R)) * R;
  const ob = (23.439291 - T * .0130042 + .00256 * Math.cos((125.04 - 1934.136 * T) * R)) * R, dek = Math.asin(Math.sin(ob) * Math.sin(l));
  const y = Math.tan(ob / 2) ** 2, L0 = L * R, rc = 4 / R * (y * Math.sin(2 * L0) - 2 * e * Math.sin(M) + 4 * e * y * Math.sin(M) * Math.cos(2 * L0) - .5 * y * y * Math.sin(4 * L0) - 1.25 * e * e * Math.sin(2 * M));
  const kg = ((godz - utc) * 60 + rc + 4 * DL) / 4 - 180, h = kg * R, f = SZ * R;
  const el = Math.asin(Math.sin(f) * Math.sin(dek) + Math.cos(f) * Math.cos(dek) * Math.cos(h));
  const az = (Math.atan2(Math.sin(h), Math.cos(h) * Math.sin(f) - Math.tan(dek) * Math.cos(f)) / R + 180 + 360) % 360;
  return { az, el: el / R };
}
export const hhmm = t => `${Math.floor(t)}:${String(Math.round((t % 1) * 60)).padStart(2, '0')}`;
