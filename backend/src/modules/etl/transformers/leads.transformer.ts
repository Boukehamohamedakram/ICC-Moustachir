import { validateEmail } from '../validators/email.validator';
import { validatePhone } from '../validators/phone.validator';
import { validateRequiredFields } from '../validators/required.validator';

export interface TransformedLead {
  rowNumber: number;
  email: string;
  fullName: string;
  phoneRaw: string | null;
  phoneNormalized: string | null;
  emailValid: boolean;
  phoneValid: boolean;
  serviceCode: string;
  projectName: string | null;
  companyName: string | null;
  projectStage: string | null;
  sectorCode: string | null;
  workshopCode: string | null;
  leadDate: Date;
  salesmanName: string | null;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class LeadsTransformer {
  static transform(
    row: Record<string, any>,
    rowNumber: number,
    sourceSystemCode: string,
    additionalCtx?: { workshopCode?: string }
  ): TransformedLead {
    const errors: TransformedLead['errors'] = [];

    let emailRaw: any = null;
    let phoneRaw: any = null;
    let fullNameRaw: any = '';
    let serviceCode = 'unknown';
    let leadDate = new Date();
    let salesmanName: string | null = null;
    let companyName: string | null = null;
    let sectorCode: string | null = null;
    let workshopCode = additionalCtx?.workshopCode || null;

    if (sourceSystemCode === 'marketing_campaign') {
      // Columns: created_time, full_name, phone_number, email, service_column (any column containing "service")
      fullNameRaw = row['full_name'] || '';
      emailRaw = row['email'];
      phoneRaw = row['phone_number'];

      // Extract leadDate
      if (row['created_time']) {
        const d = new Date(row['created_time']);
        if (!isNaN(d.getTime())) {
          leadDate = d;
        }
      }

      // Detect service column
      const serviceColKey = Object.keys(row).find((k) => k.toLowerCase().includes('service'));
      if (serviceColKey && row[serviceColKey]) {
        const val = String(row[serviceColKey]).trim().toLowerCase();
        if (val.includes('dev website') || val.includes('branding') || val.includes('landing page')) {
          serviceCode = 'com';
        } else if (val.includes('consulting')) {
          serviceCode = 'consulting';
        } else {
          serviceCode = 'unknown';
        }
      }
    } else if (sourceSystemCode === 'outbound') {
      // Columns: full_name, email_address, phone_number, desired_service, salesman, company_name, activity_sector
      fullNameRaw = row['full_name'] || '';
      emailRaw = row['email_address'];
      phoneRaw = row['phone_number'];
      salesmanName = row['salesman'] ? String(row['salesman']).trim() : null;
      companyName = row['company_name'] ? String(row['company_name']).trim() : null;

      if (row['activity_sector']) {
        const sector = String(row['activity_sector']).trim();
        // Strip "activity-sectors." prefix if present
        sectorCode = sector.replace(/^activity-sectors\./, '');
      }

      if (row['desired_service']) {
        const val = String(row['desired_service']).trim();
        if (val === 'Moustachir com' || val === 'Moustachir COM') {
          serviceCode = 'com';
        } else if (val === 'Moustachir academy' || val === 'Moustachir Academy') {
          serviceCode = 'academy';
        } else if (val === 'Moustachir consulting') {
          serviceCode = 'consulting';
        } else if (val === 'Moustachir rentabilité') {
          serviceCode = 'rentabilite';
        } else if (val === 'Idarati' || val === 'idarati') {
          serviceCode = 'idarati';
        } else {
          serviceCode = 'unknown';
        }
      }
    } else if (sourceSystemCode === 'website') {
      // Columns: full_name, email_address/email, phone_number/phone
      fullNameRaw = row['full_name'] || '';
      emailRaw = row['email'] || row['email_address'];
      phoneRaw = row['phone'] || row['phone_number'];
    }

    // Clean / Validate
    const { emailNormalized, isValid: emailValid } = validateEmail(emailRaw);
    const { phoneNormalized, isValid: phoneValid, phoneRaw: phoneStr } = validatePhone(phoneRaw);

    // Check required fields
    const hasRequired = validateRequiredFields(emailNormalized, phoneStr);
    if (!hasRequired) {
      errors.push({
        row: rowNumber,
        field: 'email/phone',
        issue: 'missing_required',
        rawValue: { email: emailRaw, phone: phoneRaw },
        action: 'rejected',
      });
    }

    if (emailRaw && !emailValid) {
      errors.push({
        row: rowNumber,
        field: 'email',
        issue: 'invalid_format',
        rawValue: emailRaw,
        action: 'flagged_kept',
      });
    }

    if (phoneRaw && !phoneValid) {
      errors.push({
        row: rowNumber,
        field: 'phone',
        issue: 'invalid_format',
        rawValue: phoneRaw,
        action: 'flagged_kept',
      });
    }

    return {
      rowNumber,
      email: emailNormalized,
      fullName: String(fullNameRaw).trim(),
      phoneRaw: phoneStr || null,
      phoneNormalized,
      emailValid,
      phoneValid,
      serviceCode,
      projectName: null,
      companyName,
      projectStage: null,
      sectorCode,
      workshopCode,
      leadDate,
      salesmanName,
      errors,
    };
  }
}
