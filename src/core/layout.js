// Misure comuni a tutte le postazioni: le stesse di tools/mondi/arredi.py. L'origine e' la pedana, si guarda verso -z.
export const BANCO = { y: .94, z: -.66, rx: Math.PI / 10, w: 1.66, d: .56 };            // piano inclinato di 18 gradi
export const LETT = { x: 0, y: 1.2215, z: -.984, rx: -14 * Math.PI / 180, w: 1.48, h: .262 };  // schermo di lettura
export const STELE = { x: -1.46, y: 1.60, z: -1.16, ry: 40 * Math.PI / 180, w: 1.10, h: 1.28 };
export const MONDI = {
  core: { r: 0, st: [180], rp: 1.9, cielo: 'core', raggio: 5.4, spawn: [0, 0, .2, 0], atto: 0 },
  dune: { st: [-66, -22, 22, 66], rp: 3.2, cielo: 'dune', raggio: 6.4, spawn: [0, 0, 1.6, 0], portale: [0, 0, 5.75], atto: 1 },
  forgia: { st: [-66, -22, 22, 66], rp: 3.0, cielo: 'forgia', raggio: 5.8, spawn: [0, 0, 1.6, 0], portale: [0, 0, 8.6], atto: 2 },
  officina: { st: [-66, -22, 22, 66], rp: 3.1, cielo: 'officina', raggio: 7.2, spawn: [0, 0, 2.2, 0], portale: [0, 0, 7.25], atto: 3 },
  labirinto: { st: [-66, -22, 22, 66], rp: 3.1, cielo: 'labirinto', raggio: 7.0, spawn: [0, 0, 2.0, 0], portale: [0, 0, 6.5], atto: 4 },
  citta: { st: [-140, -100, -60, -20, 20, 60, 100, 140], rp: 3.9, cielo: 'citta', raggio: 8.4, spawn: [0, 0, 1.2, 0], portale: [0, 0, 7.6], atto: 5 },
  sandbox: { st: [-60, -20, 20, 60], rp: 3.0, cielo: 'sandbox', raggio: 6.0, spawn: [0, 0, 1.8, 0], portale: [0, 0, 5.7], atto: 6 }
};
export const PORTE = { dune: -92, forgia: -61, officina: -30, labirinto: 30, citta: 61, sandbox: 92 }, PORTE_R = 5.9;
