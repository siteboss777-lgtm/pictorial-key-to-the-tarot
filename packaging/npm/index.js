'use strict';

// Tables are loaded on first access, so requiring the package is cheap.
const lazy = (file) => {
  let cache;
  return () => (cache ??= require(`./data/${file}.json`));
};
const cards = lazy('cards');
const recurrences = lazy('recurrences');
const celticCross = lazy('celtic_cross');

module.exports = {
  get cards() { return cards(); },
  get recurrences() { return recurrences(); },
  get celticCross() { return celticCross(); },
  /** Find a card by id ("the-fool", "ace-of-cups") or name ("The Fool"), case-insensitive. */
  card(query) {
    const q = String(query).trim().toLowerCase();
    return cards().find((c) => c.id === q || c.name.toLowerCase() === q);
  },
};
