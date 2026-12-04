import { useState, useMemo, useRef, useEffect, useCallback } from 'react';
import { api } from '../api';
import { adaptPlaces, type SearchPlace } from '../api/adapters';
import { useI18n } from '../i18n/I18nProvider';
import { localizedText } from '../i18n/catalog';
import { usePlaceSearch } from './usePlaceSearch';
import { usePresence } from './usePresence';
import { useSearchDismiss } from './useSearchDismiss';

export function useSearchController({
  initialQuery,
  initialSearching,
  preview,
  overlayVisible,
}: {
  initialQuery: string;
  initialSearching: boolean;
  preview: string | null;
  overlayVisible: boolean;
}) {
  const { locale, t } = useI18n();
  const inputRef = useRef<HTMLInputElement>(null);
  const [query, setQuery] = useState(initialQuery);
  const [searching, setSearching] = useState(initialSearching);
  const [chosenPlace, setChosenPlace] = useState<SearchPlace | null>(null);
  const placeName = chosenPlace
    ? localizedText(chosenPlace.labels, locale) || chosenPlace.name
    : '';
  const placeSearch = usePlaceSearch(query, searching);
  const searchSnapshot = useMemo(
    () =>
      searching
        ? {
            query,
            places: placeSearch.places,
            loading: placeSearch.loading,
            error: placeSearch.error,
          }
        : null,
    [
      searching,
      query,
      placeSearch.places,
      placeSearch.loading,
      placeSearch.error,
    ],
  );
  const searchPresence = usePresence(searchSnapshot);
  useEffect(() => {
    if (preview !== 'results' || chosenPlace) return;
    const controller = new AbortController();
    api
      .searchPlaces(t('place.zhytomyrska.name'), { signal: controller.signal })
      .then((rows) => {
        if (!controller.signal.aborted)
          setChosenPlace(adaptPlaces(rows, locale)[0] ?? null);
      })
      .catch(() => {});
    return () => controller.abort();
  }, [chosenPlace, locale, t, preview]);
  useEffect(() => {
    if (!searching && chosenPlace)
      setQuery(`${placeName}, ${t('common.city')}`);
  }, [placeName, chosenPlace, searching, t]);
  const cancelSearch = useCallback(() => {
    setSearching(false);
    setQuery(chosenPlace ? `${placeName}, ${t('common.city')}` : '');
    inputRef.current?.blur();
  }, [chosenPlace, placeName, t]);
  useSearchDismiss(searching && !overlayVisible, cancelSearch);
  useEffect(() => {
    if (searching && !overlayVisible)
      inputRef.current?.focus({ preventScroll: true });
  }, [searching, overlayVisible]);

  const chooseSearchPlace = (place: SearchPlace) => {
    setChosenPlace(place);
    setQuery(
      `${localizedText(place.labels, locale) || place.name}, ${t('common.city')}`,
    );
    setSearching(false);
    inputRef.current?.blur();
  };
  return {
    query,
    setQuery,
    searching,
    setSearching,
    chosenPlace,
    placeName,
    placeSearch,
    searchPresence,
    inputRef,
    cancelSearch,
    chooseSearchPlace,
  };
}
