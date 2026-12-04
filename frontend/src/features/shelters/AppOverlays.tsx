import type { Dispatch, SetStateAction } from 'react';
import type { Overlay, createPreviewState } from './preview';
import type { Filters, Shelter } from './model';
import type { useShelterDetails } from '../../hooks/useShelterDetails';
import type { useGeolocation } from '../../hooks/useGeolocation';
import { DetailsState } from './DetailsState';
import { FiltersSheet } from './FiltersSheet';
import { ShelterDetails } from './ShelterDetails';
import { FeedbackSheet } from './FeedbackSheet';
import { LocationSheet } from './LocationSheet';
import {
  MenuSheet,
  AboutSheet,
  AddShelterSheet,
  ConfirmationSheet,
  type MenuView,
} from './MenuSheets';

type Props = {
  overlay: Overlay;
  displayedOverlay: Overlay;
  exiting: boolean;
  finishExit: () => void;
  setOverlay: (overlay: Overlay) => void;
  close: () => void;
  navigateMenu: (view: MenuView) => void;
  filters: Filters;
  candidates: Shelter[];
  setFilters: Dispatch<SetStateAction<Filters>>;
  selected: Shelter | null;
  setSelected: (shelter: Shelter | null) => void;
  detailsMode: string;
  setDetailsMode: Dispatch<SetStateAction<string>>;
  details: ReturnType<typeof useShelterDetails>;
  distance: boolean;
  openFeedback: (shelter?: Shelter | null) => void;
  feedbackShelter: Shelter | null;
  closeFeedback: () => void;
  feedbackBackToMap: () => void;
  previewState: ReturnType<typeof createPreviewState>;
  preview: string | null;
  geo: ReturnType<typeof useGeolocation>;
  steps: boolean;
  setSteps: Dispatch<SetStateAction<boolean>>;
  search: () => void;
};

export function AppOverlays({
  overlay,
  displayedOverlay,
  exiting,
  finishExit,
  setOverlay,
  close,
  navigateMenu,
  filters,
  candidates,
  setFilters,
  selected,
  setSelected,
  detailsMode,
  setDetailsMode,
  details,
  distance,
  openFeedback,
  feedbackShelter,
  closeFeedback,
  feedbackBackToMap,
  previewState,
  preview,
  geo,
  steps,
  setSteps,
  search,
}: Props) {
  if (!displayedOverlay) return null;
  return (
    <div
      className={`overlay-stage ${exiting ? 'overlay-stage--exiting' : ''}`}
      inert={exiting}
      aria-hidden={exiting || undefined}
      onTransitionEnd={(event) => {
        if (
          event.propertyName === 'transform' &&
          event.target instanceof HTMLElement &&
          event.target.classList.contains('overlay-motion')
        )
          finishExit();
      }}
    >
      <div className="overlay-motion">
        {displayedOverlay === 'menu' && (
          <MenuSheet onClose={close} onNavigate={navigateMenu} />
        )}
        {displayedOverlay === 'about' && <AboutSheet onClose={close} />}
        {displayedOverlay === 'add' && (
          <AddShelterSheet
            onClose={close}
            onComplete={() => {
              if (overlay === 'add') setOverlay('sent');
            }}
          />
        )}
        {displayedOverlay === 'filters' && (
          <FiltersSheet
            filters={filters}
            shelters={candidates}
            onClose={close}
            onApply={(value) => {
              setFilters(value);
              setSelected(null);
              close();
            }}
          />
        )}
        {displayedOverlay === 'details' &&
          selected &&
          (detailsMode !== 'ready' ||
          details.loading ||
          details.error ||
          !details.shelter ? (
            <DetailsState
              name={selected.name}
              loading={detailsMode === 'loading' || details.loading}
              onClose={close}
              onRetry={() => {
                setDetailsMode('ready');
                details.retry();
              }}
            />
          ) : (
            <ShelterDetails
              shelter={details.shelter}
              distance={distance}
              onClose={close}
              onFeedback={() => openFeedback(details.shelter ?? selected)}
            />
          ))}
        {displayedOverlay === 'feedback' && (
          <FeedbackSheet
            key={feedbackShelter?.id ?? 'site'}
            initialError={previewState.feedbackError}
            previewSending={previewState.feedbackSending}
            initialName={previewState.feedbackName}
            initialComment={previewState.feedbackComment}
            shelter={feedbackShelter}
            onClose={closeFeedback}
            onComplete={() => {
              if (overlay === 'feedback') setOverlay('feedback-sent');
            }}
          />
        )}
        {displayedOverlay === 'location' && (
          <LocationSheet
            blockedAgain={geo.blockedAgain || preview === 'location-blocked'}
            status={
              preview === 'denied' || preview === 'location-blocked'
                ? 'denied'
                : preview === 'outside'
                  ? 'outside'
                  : preview === 'location-unavailable'
                    ? 'unavailable'
                    : geo.status
            }
            steps={steps}
            onClose={close}
            onSearch={search}
            onLocate={geo.locate}
            onSteps={() => setSteps(true)}
          />
        )}
        {(displayedOverlay === 'sent' ||
          displayedOverlay === 'feedback-sent') && (
          <ConfirmationSheet
            feedback={displayedOverlay === 'feedback-sent'}
            onClose={
              displayedOverlay === 'feedback-sent' ? feedbackBackToMap : close
            }
          />
        )}
      </div>
    </div>
  );
}
