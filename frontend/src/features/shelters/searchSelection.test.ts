import assert from 'node:assert/strict';
import test from 'node:test';
import { createSearchSelection } from './searchSelection';

test('search selections preserve the result identity and coordinates', () => {
  const selection = createSearchSelection(
    {
      id: '42',
      name: 'Житловий будинок',
      description: 'Софіївська, 7 · укриття',
      kind: 'address',
      coordinates: { latitude: 50.45, longitude: 30.52 },
      labels: { uk: 'Житловий будинок', en: 'Residential building' },
    },
    'Не вказано',
  );

  assert.deepEqual(selection, {
    id: '42',
    name: 'Житловий будинок',
    address: 'Софіївська, 7',
    district: '',
    kind: 'address',
    access: 'unknown',
    capacity: 'Не вказано',
    facilities: [],
    coordinates: { latitude: 50.45, longitude: 30.52 },
  });
});
