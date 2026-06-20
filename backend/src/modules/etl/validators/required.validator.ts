export const validateRequiredFields = (email: any, phone: any): boolean => {
  const hasEmail = email !== null && email !== undefined && String(email).trim() !== '';
  const hasPhone = phone !== null && phone !== undefined && String(phone).trim() !== '';
  return hasEmail || hasPhone;
};
