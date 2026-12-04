import { haversine, type Coordinates } from '../../geo';
import { demoSearchRadiusMeters, demoUserCoordinates } from './demoCoordinates';
import { withinMapBounds, type MapBounds } from './mapModel';
import type { Shelter } from './model';

export interface CandidateOptions {
  place?: Coordinates;
  location: Coordinates | null;
  nearby: boolean;
  searchBounds: MapBounds | null;
}

// Keep the existing client-side behavior until the server search contract is agreed.
export function selectCandidates(
  shelters: Shelter[],
  { place, location, nearby, searchBounds }: CandidateOptions,
) {
  const origin = place || location || (nearby ? demoUserCoordinates : null);
  const rows = shelters.filter((s) =>
    searchBounds
      ? withinMapBounds(s.coordinates, searchBounds)
      : !place || haversine(s.coordinates, place) <= demoSearchRadiusMeters,
  );
  return origin
    ? rows.sort(
        (a, b) =>
          haversine(a.coordinates, origin) - haversine(b.coordinates, origin),
      )
    : rows;
}
