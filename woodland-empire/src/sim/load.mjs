// Node-only loader for the design data. The browser build gets the same data from a generated module.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { indexData } from './model.mjs';

export const DATA_FILES = ['economy', 'trees', 'villages', 'vehicles', 'employees', 'machines', 'products', 'levels', 'events', 'research'];

export function readRaw(dir) {
  return Object.fromEntries(DATA_FILES.map((f) => [f, JSON.parse(readFileSync(join(dir, `${f}.json`), 'utf8'))]));
}

export function loadData(dir) {
  return indexData(readRaw(dir));
}
