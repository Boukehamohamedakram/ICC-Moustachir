export const validateEmail = (emailRaw: any): { emailNormalized: string; isValid: boolean } => {
  if (emailRaw === null || emailRaw === undefined) {
    return { emailNormalized: '', isValid: false };
  }
  const clean = String(emailRaw).trim().toLowerCase();
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  const isValid = emailRegex.test(clean);
  return { emailNormalized: clean, isValid };
};
