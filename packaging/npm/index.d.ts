export interface Card {
  id: string;
  name: string;
  arcana: 'major' | 'minor';
  number: number;
  suit: 'Wands' | 'Cups' | 'Swords' | 'Pentacles' | null;
  rank: string | null;
  /** Waite's description of the card's design and symbolism (Part II for the trumps). */
  description: string;
  upright: string;
  reversed: string;
  additional_upright: string;
  additional_reversed: string;
  /** The card's name as printed in the meanings section. */
  name_in_meanings: string;
}

export interface Recurrence {
  rank: string;
  count: number;
  position: 'upright' | 'reversed';
  meaning: string;
}

export interface CelticCrossPosition {
  position: number;
  name: string;
  text: string;
}

export const cards: Card[];
export const recurrences: Recurrence[];
export const celticCross: CelticCrossPosition[];
export function card(query: string): Card | undefined;
