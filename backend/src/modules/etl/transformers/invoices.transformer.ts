import { validateEmail } from '../validators/email.validator';

export interface TransformedInvoice {
  rowNumber: number;
  invoiceNumber: string;
  customerEmail: string;
  serviceCode: string;
  amountDzd: number;
  costDzd: number;
  marginDzd: number;
  marginPct: number | null;
  paymentStatus: string;
  dueDate: Date | null;
  paidAt: Date | null;
  daysToPayment: number | null;
  employeeName: string | null;
  invoiceDate: Date;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class InvoicesTransformer {
  static transform(row: Record<string, any>, rowNumber: number): TransformedInvoice {
    const errors: TransformedInvoice['errors'] = [];

    const invoiceNumber = row['invoice_number'] ? String(row['invoice_number']).trim() : '';
    if (!invoiceNumber) {
      errors.push({
        row: rowNumber,
        field: 'invoice_number',
        issue: 'missing_required',
        rawValue: row['invoice_number'],
        action: 'rejected',
      });
    }

    const emailRaw = row['customer_email'];
    const { emailNormalized, isValid: emailValid } = validateEmail(emailRaw);

    if (!emailRaw || !emailValid) {
      errors.push({
        row: rowNumber,
        field: 'customer_email',
        issue: !emailRaw ? 'missing_required' : 'invalid_format',
        rawValue: emailRaw,
        action: !emailRaw ? 'rejected' : 'flagged_kept',
      });
    }

    const serviceCode = row['service_code'] ? String(row['service_code']).trim().toLowerCase() : 'unknown';
    const employeeName = row['employee_name'] ? String(row['employee_name']).trim() : null;

    let amountDzd = 0;
    if (row['amount_dzd'] !== undefined && row['amount_dzd'] !== null && row['amount_dzd'] !== '') {
      amountDzd = Number(row['amount_dzd']);
    }
    if (isNaN(amountDzd) || amountDzd <= 0) {
      errors.push({
        row: rowNumber,
        field: 'amount_dzd',
        issue: 'invalid_amount',
        rawValue: row['amount_dzd'],
        action: 'flagged_kept',
      });
    }

    let costDzd = 0;
    if (row['cost_dzd'] !== undefined && row['cost_dzd'] !== null && row['cost_dzd'] !== '') {
      costDzd = Number(row['cost_dzd']);
      if (isNaN(costDzd)) costDzd = 0;
    }

    const marginDzd = amountDzd - costDzd;
    const marginPct = amountDzd > 0 ? marginDzd / amountDzd : null;

    const paymentStatus = row['payment_status'] ? String(row['payment_status']).trim().toLowerCase() : 'pending';

    let dueDate: Date | null = null;
    if (row['due_date']) {
      const d = new Date(row['due_date']);
      if (!isNaN(d.getTime())) {
        dueDate = d;
      }
    }

    let paidAt: Date | null = null;
    if (row['paid_at']) {
      const d = new Date(row['paid_at']);
      if (!isNaN(d.getTime())) {
        paidAt = d;
      }
    }

    let invoiceDate = new Date();
    if (row['invoice_date'] || row['date']) {
      const d = new Date(row['invoice_date'] || row['date']);
      if (!isNaN(d.getTime())) {
        invoiceDate = d;
      }
    } else if (dueDate) {
      // Fallback: assume invoice date is 30 days before due date
      invoiceDate = new Date(dueDate.getTime() - 30 * 24 * 60 * 60 * 1000);
    }

    let daysToPayment: number | null = null;
    if (paidAt && paymentStatus === 'paid') {
      const diffTime = paidAt.getTime() - invoiceDate.getTime();
      daysToPayment = Math.max(0, Math.ceil(diffTime / (1000 * 60 * 60 * 24)));
    }

    return {
      rowNumber,
      invoiceNumber,
      customerEmail: emailNormalized,
      serviceCode,
      amountDzd,
      costDzd,
      marginDzd,
      marginPct,
      paymentStatus,
      dueDate,
      paidAt,
      daysToPayment,
      employeeName,
      invoiceDate,
      errors,
    };
  }
}
