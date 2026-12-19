// Dates written out for the pages, and the clean-up applied to record text before a visitor reads
// it. Copied from The Belt Equation's site/src/lib/dates.ts on 2026-12-19, when John asked for the
// family's sites to carry information for the reader rather than the project's working notes.
//
// The family's rule for prose a stranger reads (sentient-horizons/editorial/dates-in-prose.md,
// John 2026-10-21) writes a date the way it is said: month name, day with its ending, comma,
// year ("October 11th, 2026"). Formatted from the date's own digits, so a date never shifts by a
// day with the machine's time zone. Data files, ids and file names keep year-month-day; only what
// is read on a page is spelled out.
const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

const ordinal = (d: number): string => {
  const rem100 = d % 100;
  if (rem100 >= 11 && rem100 <= 13) return `${d}th`;
  switch (d % 10) {
    case 1: return `${d}st`;
    case 2: return `${d}nd`;
    case 3: return `${d}rd`;
    default: return `${d}th`;
  }
};

/** "October 16th, 2026" from "2026-10-16". */
export const longDate = (iso: string): string => {
  const [y, m, d] = iso.split('-').map(Number);
  if (!y || !m || !d || m < 1 || m > 12) return iso;
  return `${MONTHS[m - 1]} ${ordinal(d)}, ${y}`;
};

/** A date the world supplied, as text: "1961", "2012-01" or "2012-01-12", written out as far as it goes. */
export const worldDate = (text: string): string => {
  const parts = text.split('-').map(Number);
  if (parts.length === 1) return text;
  if (parts.length === 2) return `${MONTHS[parts[1] - 1]} ${parts[0]}`;
  return longDate(text);
};

// A pointer to one of the project's own files (docs/method.md, data/readings/2026-12-12.toml)
// means nothing to a reader and leads nowhere they can use. A bracketed pointer is dropped, and a
// sentence that rests on one is dropped whole. The files keep them.
const FILE_REF = /(?:\b(?:docs|data|scripts)\/[\w./-]+|\b[\w-]+\.(?:md|toml|py)\b)/;
// The method document is named in words where a sentence leans on it for a figure, so the sentence
// (and its number) stays on the page.
const NAMED_DOCS: [RegExp, string][] = [[/\bdocs\/method\.md shows\b/g, 'the method shows']];
const withoutFileRefs = (raw: string): string => {
  let text = raw;
  for (const [re, words] of NAMED_DOCS) text = text.replace(re, words);
  if (!FILE_REF.test(text)) return text;
  const unbracketed = text.replace(new RegExp(`\\s*\\([^()]*${FILE_REF.source}[^()]*\\)`, 'g'), '');
  return unbracketed
    .split(/(?<=[.!?])\s+(?=[A-Z0-9"“])/)
    .filter((sentence) => !FILE_REF.test(sentence))
    .join(' ')
    .trim();
};

// Lines in the record notes that say how the project's own work was done and nothing about the
// paper or the claim: when a record was first written, which run logged it, and the reading
// procedure's step numbers. Dropped on the page; the records keep them.
const ISO = String.raw`\d{4}-\d{2}-\d{2}`;
const WORKING_LINES: RegExp[] = [
  new RegExp(String.raw`(^|\s)Written ${ISO}\.(?=\s|$)`, 'g'),
  new RegExp(String.raw`(^|\s)Logged by the first weekly reading, ${ISO}; the reading record says which records it was read against and with what verdict\.(?=\s|$)`, 'g'),
  new RegExp(String.raw`(^|\s)Logged by hand on ${ISO}(?: in the catch-up pass over this year's journals)?, not by a reading\.(?=\s|$)`, 'g'),
];
const withoutWorkingLines = (text: string): string => {
  let out = text;
  for (const re of WORKING_LINES) out = out.replace(re, '$1');
  return out
    .replace(/, as step 1a of the weekly reading does/g, '')
    .replace(/ of step 1a/g, '')
    .replace(/, and the schema's own example of a revision names this id; logged so that session A's factor file can link to it\./g, '.')
    .replace(/\s{2,}/g, ' ')
    .trim();
};

/**
 * Spell out every year-month-day date inside a run of prose: "Decided 2026-09-19." becomes
 * "Decided September 19th, 2026." A date that is part of something else is left alone: a file
 * path or address, an id, or a longer number. Pointers to the project's files and the lines
 * about how the work was done come off first.
 */
export const proseDates = (text: string | null | undefined): string => {
  if (!text) return '';
  return withoutFileRefs(withoutWorkingLines(text)).replace(
    /(^|[^\w/.:=-])(\d{4}-\d{2}-\d{2})(?![\w/-]|\.[A-Za-z])/g,
    (_m, before: string, iso: string) => before + longDate(iso),
  );
};
