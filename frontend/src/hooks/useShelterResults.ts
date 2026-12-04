import { useMemo } from 'react';
import {
  selectCandidates,
  type CandidateOptions,
} from '../features/shelters/catalogSelectors';
import {
  matchesFilters,
  type Filters,
  type Shelter,
} from '../features/shelters/model';

export function useShelterResults(
  shelters: Shelter[],
  {
    place,
    location,
    nearby,
    searchBounds,
    filters,
  }: CandidateOptions & { filters: Filters },
) {
  const candidates = useMemo(
    () => selectCandidates(shelters, { place, location, nearby, searchBounds }),
    [shelters, place, location, nearby, searchBounds],
  );
  const records = useMemo(
    () => candidates.filter((shelter) => matchesFilters(shelter, filters)),
    [candidates, filters],
  );
  return { candidates, records };
}
