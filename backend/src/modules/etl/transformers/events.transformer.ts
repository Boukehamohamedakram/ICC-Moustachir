import { validateEmail } from '../validators/email.validator';
import { validatePhone } from '../validators/phone.validator';
import { validateRequiredFields } from '../validators/required.validator';

export interface TransformedEventParticipation {
  rowNumber: number;
  email: string;
  fullName: string;
  phoneRaw: string | null;
  phoneNormalized: string | null;
  emailValid: boolean;
  phoneValid: boolean;
  eventName: string;
  eventDate: Date;
  projectStage: string;
  projectName: string | null;
  projectNameProvided: boolean;
  checkedIn: boolean;
  checkinMethod: string;
  followedUp: boolean;
  convertedToClient: boolean;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class EventsTransformer {
  static transform(row: Record<string, any>, rowNumber: number): TransformedEventParticipation {
    const errors: TransformedEventParticipation['errors'] = [];

    const fullNameRaw = row['full_name'] || '';
    const emailRaw = row['email_address'] || row['email'];

    // Handle phone stored as integer/number in Excel
    let phoneRawInput = row['phone_number'] || row['phone'];
    if (phoneRawInput !== undefined && phoneRawInput !== null) {
      phoneRawInput = String(phoneRawInput);
    }

    const { emailNormalized, isValid: emailValid } = validateEmail(emailRaw);
    const { phoneNormalized, isValid: phoneValid, phoneRaw: phoneStr } = validatePhone(phoneRawInput);

    const hasRequired = validateRequiredFields(emailNormalized, phoneStr);
    if (!hasRequired) {
      errors.push({
        row: rowNumber,
        field: 'email/phone',
        issue: 'missing_required',
        rawValue: { email: emailRaw, phone: phoneRawInput },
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

    if (phoneRawInput && !phoneValid) {
      errors.push({
        row: rowNumber,
        field: 'phone',
        issue: 'invalid_format',
        rawValue: phoneRawInput,
        action: 'flagged_kept',
      });
    }

    const eventName = row['event_name'] ? String(row['event_name']).trim() : 'Unknown Event';

    let eventDate = new Date();
    if (row['event_date']) {
      const d = new Date(row['event_date']);
      if (!isNaN(d.getTime())) {
        eventDate = d;
      }
    }

    const rawStage = row['project_stage'] ? String(row['project_stage']).trim().toLowerCase() : '';
    const validStages = ['idea_only', 'founding', 'existing', 'seeking_funding'];
    const projectStage = validStages.includes(rawStage) ? rawStage : 'unknown';

    if (row['project_stage'] && !validStages.includes(rawStage)) {
      errors.push({
        row: rowNumber,
        field: 'project_stage',
        issue: 'invalid_stage_value',
        rawValue: row['project_stage'],
        action: 'flagged_kept',
      });
    }

    const projectName = row['project_name'] ? String(row['project_name']).trim() : null;
    const projectNameProvided = !!projectName;

    return {
      rowNumber,
      email: emailNormalized,
      fullName: String(fullNameRaw).trim(),
      phoneRaw: phoneStr || null,
      phoneNormalized,
      emailValid,
      phoneValid,
      eventName,
      eventDate,
      projectStage,
      projectName,
      projectNameProvided,
      checkedIn: true,
      checkinMethod: 'manual',
      followedUp: false,
      convertedToClient: false,
      errors,
    };
  }
}
