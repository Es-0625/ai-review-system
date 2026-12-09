// Compare content across platform line endings without rewriting either input.
const normalizeNewlines = text => text.replace(/\r\n/g, '\n');
export const containsProtocolText = (source, rules) => normalizeNewlines(source).includes(normalizeNewlines(rules));
