import { validateEmail } from '../validators/email.validator';

export interface TransformedPayment {
  rowNumber: number;
  invoiceNumber: string;
  customerEmail: string;
  amountDzd: number;
  paymentMethod: string | null;
  referenceNumber: string | null;
  paidAt: Date;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class PaymentsTransformer {
  static transform(row: Record<string, any>, rowNumber: number): TransformedPayment | null {
    const paymentStatus = row['payment_status'] ? String(row['payment_status']).trim().toLowerCase() : '';
    let paidAt: Date | null = null;
    if (row['paid_at']) {
      const d = new Date(row['paid_at']);
      if (!isNaN(d.getTime())) {
        paidAt = d;
      }
    }

    // Only transform if paid
    if (paymentStatus !== 'paid' && !paidAt) {
      return null;
    }

    const errors: TransformedPayment['errors'] = [];
    const invoiceNumber = row['invoice_number'] ? String(row['invoice_number']).trim() : '';

    const emailRaw = row['customer_email'];
    const { emailNormalized, isValid: emailValid } = validateEmail(emailRaw);

    let amountDzd = 0;
    if (row['amount_dzd'] !== undefined && row['amount_dzd'] !== null && row['amount_dzd'] !== '') {
      amountDzd = Number(row['amount_dzd']);
      if (isNaN(amountDzd)) amountDzd = 0;
    }

    const paymentMethod = row['payment_method'] ? String(row['payment_method']).trim() : 'transfer';
    const referenceNumber = row['reference_number'] ? String(row['reference_number']).trim() : null;

    return {
      rowNumber,
      invoiceNumber,
      customerEmail: emailNormalized,
      amountDzd,
      paymentMethod,
      referenceNumber,
      paidAt: paidAt || new Date(),
      errors,
    };
  }
}
