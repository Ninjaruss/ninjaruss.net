import { describe, it, expect } from 'vitest';
import { resolveInitialFilter, sortShelfEntries } from '../utils/shelfWall';

describe('sortShelfEntries', () => {
  it('orders Peak and favorites first, alphabetizes each group, and keeps the input intact', () => {
    const entries = [
      { title: 'Zephyr', isPeak: false, isFavorite: false },
      { title: 'Marie', isPeak: false, isFavorite: true },
      { title: 'Usogui', isPeak: true, isFavorite: true },
      { title: 'Dark Souls 3', isPeak: true, isFavorite: false },
      { title: 'Arcane', isPeak: false, isFavorite: false },
    ];
    expect(sortShelfEntries(entries).map(entry => entry.title)).toEqual([
      'Dark Souls 3', 'Usogui', 'Marie', 'Arcane', 'Zephyr',
    ]);
    expect(entries[0].title).toBe('Zephyr');
  });
});

describe('resolveInitialFilter', () => {
  const present = new Set(['music', 'anime', 'film']);

  it('honours ?type= when present on the Shelf', () => {
    expect(resolveInitialFilter('?type=music', '', present)).toEqual({
      type: 'music',
      rewrite: true,
    });
  });

  it('falls back to All (no scrub) for a ?type= absent from the Shelf', () => {
    expect(resolveInitialFilter('?type=bogus', '', present)).toEqual({
      type: '',
      rewrite: false,
    });
  });

  it('honours a legacy #section-<type> hash when present on the Shelf', () => {
    expect(resolveInitialFilter('', '#section-anime', present)).toEqual({
      type: 'anime',
      rewrite: true,
    });
  });

  it('scrubs the URL for a legacy hash whose type is absent from the Shelf', () => {
    expect(resolveInitialFilter('', '#section-bogus', present)).toEqual({
      type: '',
      rewrite: true,
    });
  });

  it('prefers ?type= over a legacy hash when both are present', () => {
    expect(resolveInitialFilter('?type=music', '#section-anime', present)).toEqual({
      type: 'music',
      rewrite: true,
    });
  });

  it('is a no-op with no search and no hash', () => {
    expect(resolveInitialFilter('', '', present)).toEqual({
      type: '',
      rewrite: false,
    });
  });

  it('ignores a hash that does not match the #section-<type> pattern', () => {
    expect(resolveInitialFilter('', '#section-Anime', present)).toEqual({
      type: '',
      rewrite: false,
    });
    expect(resolveInitialFilter('', '#anime', present)).toEqual({
      type: '',
      rewrite: false,
    });
  });

  it('scrubs an invalid ?type= even when a legacy hash is present', () => {
    expect(
      resolveInitialFilter('?type=bogus', '#section-anime', new Set(['anime'])),
    ).toEqual({ type: '', rewrite: true });
  });
});
