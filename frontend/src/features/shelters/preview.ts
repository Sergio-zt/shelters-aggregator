import { emptyFilters, type Filters } from './model';
import type { Translator } from '../../i18n/catalog';
export type Overlay =
  | 'menu'
  | 'about'
  | 'add'
  | 'filters'
  | 'details'
  | 'feedback'
  | 'location'
  | 'sent'
  | 'feedback-sent'
  | null;
// Explicit visual preview scenarios for checking the Figma states without browser permissions.
const previewOverlays: Record<string, Overlay> = {
  menu: 'menu',
  about: 'about',
  add: 'add',
  filters: 'filters',
  details: 'details',
  feedback: 'feedback',
  location: 'location',
  sent: 'sent',
  'feedback-menu': 'feedback',
  'feedback-ready': 'feedback',
  'feedback-sending': 'feedback',
  'feedback-menu-error': 'feedback',
  'feedback-sent': 'feedback-sent',
  'details-loading': 'details',
  'details-error': 'details',
  denied: 'location',
  outside: 'location',
  'location-unavailable': 'location',
  'location-steps': 'location',
  'location-blocked': 'location',
  'feedback-error': 'feedback',
};

export function createPreviewState(preview: string | null, t: Translator) {
  const is = (...names: string[]) => names.includes(preview ?? '');
  const feedbackFilled = is(
    'feedback-error',
    'feedback-menu-error',
    'feedback-ready',
    'feedback-sending',
  );
  return {
    overlay: Object.hasOwn(previewOverlays, preview ?? '')
      ? previewOverlays[preview!]
      : null,
    query:
      preview === 'search'
        ? t('search.exampleQuery')
        : preview === 'search-empty'
          ? 'Zzzzz'
          : preview === 'results'
            ? `${t('place.zhytomyrska.name')}, ${t('common.city')}`
            : '',
    searching: is('search', 'search-empty'),
    selectedId: is(
      'details',
      'feedback',
      'feedback-error',
      'feedback-ready',
      'picked',
      'details-loading',
      'details-error',
    )
      ? 'metro-zhytomyrska'
      : null,
    feedbackShelterId: is(
      'feedback',
      'feedback-error',
      'feedback-ready',
      'feedback-sending',
    )
      ? 'metro-zhytomyrska'
      : null,
    filters: (preview === 'empty'
      ? { everyone: false, facilities: ['wifi'], always: true }
      : { ...emptyFilters, facilities: [] }) as Filters,
    steps: preview === 'location-steps',
    detailsMode:
      preview === 'details-loading'
        ? 'loading'
        : preview === 'details-error'
          ? 'error'
          : 'ready',
    mapError: preview === 'map-error',
    nearby: is(
      'nearby',
      'picked',
      'details',
      'feedback',
      'map-error',
      'loading',
      'error',
    ),
    feedbackError: is('feedback-error', 'feedback-menu-error'),
    feedbackSending: preview === 'feedback-sending',
    feedbackName: feedbackFilled ? t('feedback.exampleName') : '',
    feedbackComment: feedbackFilled ? t('feedback.example') : '',
  };
}
