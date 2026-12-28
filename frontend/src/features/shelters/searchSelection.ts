import type { SearchPlace } from '../../api/adapters';
import type { Shelter } from './model';

export function createSearchSelection(
  place: SearchPlace,
  unspecifiedCapacity: string,
): Shelter {
  const [address] = place.description.split(' · ');

  return {
    id: place.id,
    name: place.name,
    address: address || place.name,
    district: '',
    kind: place.kind,
    access: 'unknown',
    capacity: unspecifiedCapacity,
    facilities: [],
    coordinates: place.coordinates,
  };
}
