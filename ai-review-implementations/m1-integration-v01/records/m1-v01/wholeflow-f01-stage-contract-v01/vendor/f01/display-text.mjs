/** Keep supplied content on its labeled display line; original JSON strings are unchanged. */
export const displayText=value=>String(value).replaceAll('\r','\\r').replaceAll('\n','\\n').replaceAll('\u2028','\\u2028').replaceAll('\u2029','\\u2029');
