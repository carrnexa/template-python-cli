// @ts-check

/**
 * The subset of markdownlint's rule types this rule uses, defined here because markdownlint is not
 * installed in the repository.
 *
 * @typedef {object} FixInfo
 * @property {number} editColumn The 1-based column where the edit starts.
 * @property {number} deleteCount The number of characters to delete.
 * @property {string} insertText The text to insert.
 *
 * @typedef {object} RuleError
 * @property {number} lineNumber The 1-based line number.
 * @property {string} detail The detail shown after the rule description.
 * @property {[number, number]} range The 1-based column and length of the violation.
 * @property {FixInfo} [fixInfo] The edit that fixes the violation.
 *
 * @typedef {(error: RuleError) => void} RuleOnError
 *
 * @typedef {object} RuleParams
 * @property {readonly string[]} lines The lines of the file, without front matter.
 *
 * @typedef {object} Rule
 * @property {string[]} names The rule's names.
 * @property {string} description The rule's description.
 * @property {string[]} tags The rule's tags.
 * @property {"none"} parser The parser whose tokens the rule receives.
 * @property {(params: RuleParams, onError: RuleOnError) => void} function The rule's check.
 */

const EMOJI_PART = String.raw`\p{Extended_Pictographic}(?:\p{Emoji_Modifier}|\uFE0F|[\u{E0020}-\u{E007F}])*`;
const EMOJI_SEQUENCE = String.raw`${EMOJI_PART}(?:\u200D${EMOJI_PART})*`;
const UNUSUAL_SPACE = String.raw`(?! )\p{Zs}`;
const INVISIBLE = String.raw`[\p{Cf}\p{Zl}\p{Zp}]|(?!\t)\p{Cc}`;

// Emoji sequences are matched first so the zero-width joiners and tag characters inside them are
// skipped rather than reported as invisible characters.
const CHARACTER_RE = new RegExp(
  `(?<emoji>${EMOJI_SEQUENCE})|(?<space>${UNUSUAL_SPACE})|(?<invisible>${INVISIBLE})`,
  "gu",
);

/**
 * Format a character as its Unicode code point, such as `U+200B`.
 *
 * @param {string} character The character to format.
 * @returns {string} The code point in `U+XXXX` form.
 */
function formatCodePoint(character) {
  const codePoint = character.codePointAt(0) ?? 0;
  const hex = codePoint.toString(16).toUpperCase().padStart(4, "0");

  return `U+${hex}`;
}

/**
 * Report invisible characters and spaces other than the ASCII space on one line.
 *
 * Unusual spaces are replaced with an ASCII space when fixed. A deliberate one should be written
 * visibly instead, such as `&nbsp;` in prose or `~` in math.
 *
 * @param {string} line The line to check.
 * @param {number} lineNumber The 1-based line number.
 * @param {RuleOnError} onError The callback that records a violation.
 */
function checkLine(line, lineNumber, onError) {
  for (const match of line.matchAll(CHARACTER_RE)) {
    const groups = match.groups ?? {};
    if (groups.emoji !== undefined) {
      continue;
    }

    const character = match[0];
    const column = (match.index ?? 0) + 1;
    /** @type {[number, number]} */
    const range = [column, character.length];

    if (groups.space !== undefined) {
      onError({
        lineNumber,
        detail: `Unusual space: ${formatCodePoint(character)}`,
        range,
        fixInfo: {editColumn: column, deleteCount: character.length, insertText: " "},
      });
      continue;
    }

    onError({lineNumber, detail: `Invisible character: ${formatCodePoint(character)}`, range});
  }
}

/** @type {Rule} */
const invisibleCharacters = {
  names: ["invisible-characters"],
  description: "Invisible characters and spaces other than the ASCII space",
  tags: ["characters"],
  parser: "none",
  function: (params, onError) => {
    params.lines.forEach((line, index) => {
      checkLine(line, index + 1, onError);
    });
  },
};

export default invisibleCharacters;
