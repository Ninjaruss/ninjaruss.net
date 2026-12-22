/**
 * Resolve the Shelf's initial filter from URL state. `?type=` wins; a legacy
 * `#section-<type>` hash is honoured only when no `?type=` is present. A type
 * absent from the Shelf falls back to All (''). `rewrite` reports whether the
 * caller should apply the filter and rewrite the URL.
 */
export function resolveInitialFilter(
  search: string,
  hash: string,
  presentTypes: ReadonlySet<string>,
): { type: string; rewrite: boolean } {
  const params = new URLSearchParams(search);
  let type = params.get('type') ?? '';
  const legacy = /^#section-([a-z]+)$/.exec(hash);
  if (!type && legacy) type = legacy[1];
  if (type && !presentTypes.has(type)) type = '';
  return { type, rewrite: Boolean(type) || legacy !== null };
}

type ShelfSortable = { title: string; isPeak: boolean; isFavorite: boolean };

/** Peak entries first, then other favorites, then the remaining titles. */
export function sortShelfEntries<T extends ShelfSortable>(entries: T[]): T[] {
  const rank = (entry: ShelfSortable) => entry.isPeak ? 2 : Number(entry.isFavorite);
  return [...entries].sort((a, b) => rank(b) - rank(a) || a.title.localeCompare(b.title));
}
