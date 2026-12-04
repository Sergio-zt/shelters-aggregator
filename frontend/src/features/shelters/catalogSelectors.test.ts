import { test } from 'node:test';
import assert from 'node:assert/strict';
import { demoShelters } from './fixtures';
import { selectCandidates } from './catalogSelectors';

const shelters = [
  {
    ...demoShelters[0],
    id: 'far',
    coordinates: { latitude: 50.55, longitude: 30.5 },
  },
  {
    ...demoShelters[0],
    id: 'near',
    coordinates: { latitude: 50.451, longitude: 30.5 },
  },
  {
    ...demoShelters[0],
    id: 'origin',
    coordinates: { latitude: 50.45, longitude: 30.5 },
  },
];
const base = { location: null, nearby: false, searchBounds: null };
test('chosen place restricts radius and sorts without changing source catalog', () => {
  const result = selectCandidates(shelters, {
    ...base,
    place: { latitude: 50.45, longitude: 30.5 },
  });
  assert.deepEqual(
    result.map((s) => s.id),
    ['origin', 'near'],
  );
  assert.deepEqual(
    shelters.map((s) => s.id),
    ['far', 'near', 'origin'],
  );
});
test('explicit map bounds take priority over the chosen-place radius', () => {
  const result = selectCandidates(shelters, {
    ...base,
    place: { latitude: 50.45, longitude: 30.5 },
    searchBounds: { south: 50.54, north: 50.56, west: 30.4, east: 30.6 },
  });
  assert.deepEqual(
    result.map((s) => s.id),
    ['far'],
  );
});
test('geolocation sorts the full catalog, while no origin preserves catalog order', () => {
  assert.deepEqual(
    selectCandidates(shelters, base).map((s) => s.id),
    ['far', 'near', 'origin'],
  );
  assert.deepEqual(
    selectCandidates(shelters, {
      ...base,
      location: { latitude: 50.45, longitude: 30.5 },
    }).map((s) => s.id),
    ['origin', 'near', 'far'],
  );
});
