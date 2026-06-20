export interface TransformedProject {
  rowNumber: number;
  projectName: string;
  serviceCode: string;
  plannedStartDate: Date | null;
  plannedEndDate: Date | null;
  actualStartDate: Date | null;
  actualEndDate: Date | null;
  status: string;
  completionPct: number;
  satisfactionScore: number | null;
  delayDays: number | null;
  isOnTime: boolean | null;
  isDelivered: boolean;
  employeeName: string | null;
  activityType: string;
  errors: Array<{
    row: number;
    field: string;
    issue: string;
    rawValue: any;
    action: string;
  }>;
}

export class ProjectsTransformer {
  static transform(row: Record<string, any>, rowNumber: number): TransformedProject {
    const errors: TransformedProject['errors'] = [];

    const projectName = row['project_name'] ? String(row['project_name']).trim() : '';
    if (!projectName) {
      errors.push({
        row: rowNumber,
        field: 'project_name',
        issue: 'missing_required',
        rawValue: row['project_name'],
        action: 'rejected',
      });
    }

    const serviceCode = row['service_code'] ? String(row['service_code']).trim().toLowerCase() : 'unknown';
    const status = row['status'] ? String(row['status']).trim().toLowerCase() : 'planning';
    const employeeName = row['employee_name'] ? String(row['employee_name']).trim() : null;

    let plannedStartDate: Date | null = null;
    if (row['planned_start']) {
      const d = new Date(row['planned_start']);
      if (!isNaN(d.getTime())) plannedStartDate = d;
    }

    let plannedEndDate: Date | null = null;
    if (row['planned_end']) {
      const d = new Date(row['planned_end']);
      if (!isNaN(d.getTime())) plannedEndDate = d;
    }

    let actualStartDate: Date | null = null;
    if (row['actual_start']) {
      const d = new Date(row['actual_start']);
      if (!isNaN(d.getTime())) actualStartDate = d;
    } else if (plannedStartDate && status !== 'planning') {
      actualStartDate = plannedStartDate;
    }

    let actualEndDate: Date | null = null;
    if (row['actual_end']) {
      const d = new Date(row['actual_end']);
      if (!isNaN(d.getTime())) actualEndDate = d;
    }

    let completionPct = 0;
    if (row['completion_pct'] !== undefined && row['completion_pct'] !== null && row['completion_pct'] !== '') {
      completionPct = Number(row['completion_pct']);
      if (isNaN(completionPct)) completionPct = 0;
    }

    let satisfactionScore: number | null = null;
    if (row['satisfaction_score'] !== undefined && row['satisfaction_score'] !== null && row['satisfaction_score'] !== '') {
      satisfactionScore = Number(row['satisfaction_score']);
      if (isNaN(satisfactionScore)) {
        satisfactionScore = null;
      }
    }

    // Calculations
    let delayDays: number | null = null;
    let isOnTime: boolean | null = null;

    if (actualEndDate && plannedEndDate) {
      const diffTime = actualEndDate.getTime() - plannedEndDate.getTime();
      delayDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      isOnTime = delayDays <= 0;
    } else if (plannedEndDate && status !== 'completed' && status !== 'cancelled') {
      // Running late if current date > planned_end
      const diffTime = Date.now() - plannedEndDate.getTime();
      if (diffTime > 0) {
        delayDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        isOnTime = false;
      } else {
        delayDays = 0;
        isOnTime = true;
      }
    }

    const isDelivered = status === 'completed' || !!actualEndDate;
    const activityType = isDelivered ? 'delivery' : (status === 'planning' ? 'start' : 'review');

    return {
      rowNumber,
      projectName,
      serviceCode,
      plannedStartDate,
      plannedEndDate,
      actualStartDate,
      actualEndDate,
      status,
      completionPct,
      satisfactionScore,
      delayDays,
      isOnTime,
      isDelivered,
      employeeName,
      activityType,
      errors,
    };
  }
}
