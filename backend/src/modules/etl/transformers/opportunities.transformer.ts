import { validateEmail } from '../validators/email.validator';

export interface TransformedOpportunity {
  rowNumber: number;
  customerEmail: string;
  employeeName: string | null;
  serviceCode: string;
  fromStatus: string;
  toStatus: string;
  stageDate: Date;
  dealValueDzd: number;
  isWon: boolean;
  isLost: boolean;
  lossReason: string | null;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class OpportunitiesTransformer {
  static transform(row: Record<string, any>, rowNumber: number): TransformedOpportunity {
    const errors: TransformedOpportunity['errors'] = [];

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

    const employeeName = row['employee_name'] ? String(row['employee_name']).trim() : null;
    const serviceCode = row['service_code'] ? String(row['service_code']).trim().toLowerCase() : 'unknown';

    const fromStatus = row['from_status'] ? String(row['from_status']).trim().toLowerCase() : '';
    const toStatus = row['to_status'] ? String(row['to_status']).trim().toLowerCase() : '';

    const validStatuses = ['new', 'contacted', 'qualified', 'proposal', 'won', 'lost'];
    if (!validStatuses.includes(toStatus)) {
      errors.push({
        row: rowNumber,
        field: 'to_status',
        issue: 'invalid_status_value',
        rawValue: row['to_status'],
        action: 'flagged_kept',
      });
    }

    let stageDate = new Date();
    if (row['stage_date']) {
      const d = new Date(row['stage_date']);
      if (!isNaN(d.getTime())) {
        stageDate = d;
      }
    }

    let dealValueDzd = 0;
    if (row['deal_value_dzd'] !== undefined && row['deal_value_dzd'] !== null && row['deal_value_dzd'] !== '') {
      dealValueDzd = Number(row['deal_value_dzd']);
      if (isNaN(dealValueDzd)) {
        dealValueDzd = 0;
        errors.push({
          row: rowNumber,
          field: 'deal_value_dzd',
          issue: 'invalid_number',
          rawValue: row['deal_value_dzd'],
          action: 'flagged_kept',
        });
      }
    }

    const isWon = toStatus === 'won';
    const isLost = toStatus === 'lost';
    const lossReason = isLost ? row['loss_reason'] || 'Unknown' : null;

    return {
      rowNumber,
      customerEmail: emailNormalized,
      employeeName,
      serviceCode,
      fromStatus,
      toStatus,
      stageDate,
      dealValueDzd,
      isWon,
      isLost,
      lossReason,
      errors,
    };
  }
}
