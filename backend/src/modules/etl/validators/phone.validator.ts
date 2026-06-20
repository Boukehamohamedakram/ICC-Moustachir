export const validatePhone = (
  phoneRaw: any
): { phoneRaw: string; phoneNormalized: string | null; isValid: boolean } => {
  if (phoneRaw === null || phoneRaw === undefined || phoneRaw === '') {
    return { phoneRaw: '', phoneNormalized: null, isValid: false };
  }

  const rawStr = String(phoneRaw).trim();
  // Strip prefix "p:", "+", spaces, dashes, parentheses
  let cleaned = rawStr.replace(/^(p:|\+)/gi, '').replace(/[\s\-\(\)]/g, '');

  let normalized = cleaned;
  if (/^\d{9}$/.test(cleaned)) {
    // 9 digits -> prepend "+213"
    normalized = '+213' + cleaned;
  } else if (/^0\d{9}$/.test(cleaned)) {
    // Starts "0" and 10 digits -> replace leading 0 with "+213"
    normalized = '+213' + cleaned.substring(1);
  } else if (/^\d{11,15}$/.test(cleaned)) {
    normalized = '+' + cleaned;
  } else if (/^213\d{9}$/.test(cleaned)) {
    normalized = '+' + cleaned;
  } else {
    // Fallback prefix
    normalized = cleaned ? '+' + cleaned : '';
  }

  const isValid = normalized.startsWith('+') && /^\+\d{10,15}$/.test(normalized);

  return {
    phoneRaw: rawStr,
    phoneNormalized: isValid ? normalized : (normalized || null),
    isValid,
  };
};
