import fs from 'fs';
import path from 'path';
import { prisma } from '../../shared/prisma';
import { logger } from '../../shared/logger';
import { CsvParser } from '../ingest/parsers/csv.parser';
import { ExcelParser } from '../ingest/parsers/excel.parser';
import { LeadsTransformer } from './transformers/leads.transformer';
import { OpportunitiesTransformer } from './transformers/opportunities.transformer';
import { InvoicesTransformer } from './transformers/invoices.transformer';
import { PaymentsTransformer } from './transformers/payments.transformer';
import { EventsTransformer } from './transformers/events.transformer';
import { ProjectsTransformer } from './transformers/projects.transformer';
import { Deduplicator } from './deduplicator';

// Socket emitter type
type SocketEmitter = (event: string, data: any) => void;

export class EtlOrchestrator {
  private static socketEmitter: SocketEmitter | null = null;

  static setSocketEmitter(emitter: SocketEmitter) {
    this.socketEmitter = emitter;
  }

  private static emitProgress(batchId: string, stage: string, progress: number, details?: string) {
    if (this.socketEmitter) {
      this.socketEmitter('ingest_progress', {
        batchId,
        stage,
        progress,
        details,
      });
    }
  }

  static async processJob(batchId: string, filePath: string, filename: string, sourceSystemCode: string, uploadedBy: string) {
    const startTime = Date.now();
    logger.info(`Starting ETL job for batch ${batchId}, file: ${filename}, source: ${sourceSystemCode}`);
    this.emitProgress(batchId, 'Analyse', 10, 'Lecture et analyse du fichier...');

    let rowCountRaw = 0;
    let rowCountCleaned = 0;
    let rowCountRejected = 0;
    let rowCountDuplicate = 0;
    const allErrors: any[] = [];

    try {
      // 1. Read file buffer
      if (!fs.existsSync(filePath)) {
        throw new Error(`File not found at path: ${filePath}`);
      }
      const buffer = fs.readFileSync(filePath);
      const ext = path.extname(filename).toLowerCase();

      // 2. Parse file
      let sheetsData: Array<{ sheetName: string; rows: any[]; headers: string[] }> = [];

      if (ext === '.csv') {
        const parseResult = CsvParser.parse(buffer);
        sheetsData.push({
          sheetName: 'default',
          rows: parseResult.rows,
          headers: parseResult.headers,
        });
      } else if (ext === '.xlsx' || ext === '.xls') {
        const excelSheets = ExcelParser.parse(buffer);
        sheetsData = excelSheets.map((s) => ({
          sheetName: s.sheetName,
          rows: s.rows,
          headers: s.headers,
        }));
      } else {
        throw new Error(`Unsupported file extension: ${ext}`);
      }

      rowCountRaw = sheetsData.reduce((acc, s) => acc + s.rows.length, 0);
      logger.info(`Parsed ${rowCountRaw} rows across ${sheetsData.length} sheets`);
      this.emitProgress(batchId, 'Validation', 30, `Validation de ${rowCountRaw} lignes...`);

      // Resolve Source System from DB
      const sourceSystem = await prisma.dimSourceSystem.findUnique({
        where: { code: sourceSystemCode },
      });
      if (!sourceSystem) {
        throw new Error(`Invalid source system code: ${sourceSystemCode}`);
      }

      // Preload Employees to optimize lookup in-memory
      const employees = await prisma.dimEmployee.findMany();

      // Helper for Employee fuzzy matching
      const resolveEmployee = async (tx: any, salesmanName: string | null): Promise<string> => {
        if (!salesmanName) {
          const unassigned = employees.find((emp) => emp.canonicalName === 'Unassigned');
          return unassigned?.id || '';
        }

        const nameClean = salesmanName.trim().toLowerCase();

        // Exact or variant match
        const found = employees.find(
          (emp) =>
            emp.canonicalName.toLowerCase() === nameClean ||
            emp.rawNameVariants.map((v) => v.toLowerCase()).includes(nameClean)
        );

        if (found) {
          return found.id;
        }

        // Create new employee
        const newEmp = await tx.dimEmployee.create({
          data: {
            canonicalName: salesmanName,
            rawNameVariants: [nameClean],
            role: 'salesman',
            isActive: true,
          },
        });
        // Push to local list to save DB calls in subsequent rows
        employees.push(newEmp);
        return newEmp.id;
      };

      // Helper for Date lookup/fallback
      const resolveDateId = (dateVal: Date): string => {
        const y = dateVal.getUTCFullYear();
        const m = dateVal.getUTCMonth() + 1;
        const d = dateVal.getUTCDate();
        return `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      };

      // 3 & 4 & 5. Loop sheets and rows to Transform and Deduplicate
      this.emitProgress(batchId, 'Transformation', 60, 'Transformation et dédoublonnage...');

      // Let's do this in a single transaction
      await prisma.$transaction(async (tx) => {
        for (const sheet of sheetsData) {
          let workshopCode: string | null = null;
          if (sourceSystemCode === 'website') {
            // Detect sheet name pattern
            const sn = sheet.sheetName.toLowerCase();
            if (sn.includes('workshop1')) workshopCode = 'workshop1';
            else if (sn.includes('workshop2')) workshopCode = 'workshop2';
            else if (sn.includes('workshop3')) workshopCode = 'workshop3';
            else if (sn.includes('workshop4')) workshopCode = 'workshop4';
          }

          // Pre-transform rows
          const parsedRows: any[] = [];
          for (const rawRow of sheet.rows) {
            let transformed: any = null;

            if (sourceSystemCode === 'marketing_campaign' || sourceSystemCode === 'outbound' || (sourceSystemCode === 'website' && !workshopCode)) {
              transformed = LeadsTransformer.transform(rawRow.data, rawRow.rowNumber, sourceSystemCode);
            } else if (sourceSystemCode === 'website' && workshopCode) {
              transformed = LeadsTransformer.transform(rawRow.data, rawRow.rowNumber, sourceSystemCode, { workshopCode });
            } else if (sourceSystemCode === 'event') {
              transformed = EventsTransformer.transform(rawRow.data, rawRow.rowNumber);
            } else if (sourceSystemCode === 'finance') {
              transformed = InvoicesTransformer.transform(rawRow.data, rawRow.rowNumber);
            } else if (sourceSystemCode === 'crm_pipeline') {
              transformed = OpportunitiesTransformer.transform(rawRow.data, rawRow.rowNumber);
            } else if (sourceSystemCode === 'project') {
              transformed = ProjectsTransformer.transform(rawRow.data, rawRow.rowNumber);
            }

            if (transformed) {
              parsedRows.push(transformed);
            }
          }

          // Mark in-batch duplicates by email (where applicable)
          const rowsWithDupFlags = Deduplicator.markInternalDuplicates(parsedRows);

          // Now load row by row
          for (const row of rowsWithDupFlags) {
            // If row has fatal errors (any error with action = 'rejected'), reject the row
            const fatalError = row.errors.find((err: any) => err.action === 'rejected');
            if (fatalError) {
              rowCountRejected++;
              allErrors.push(...row.errors);
              continue;
            }

            // Save warnings to batch log
            if (row.errors.length > 0) {
              allErrors.push(...row.errors);
            }

            if (row.isInternalDup) {
              rowCountDuplicate++;
              allErrors.push({
                row: row.rowNumber,
                field: 'email',
                issue: 'internal_duplicate',
                rawValue: row.email,
                action: 'flagged_kept',
              });
              // Continue processing or skip? Spec: "kept first, rest marked isInternalDup=true. FACT rows: always insert"
              // So we keep processing but set flags.
            }

            // Perform DB ingestion
            if (sourceSystemCode === 'marketing_campaign' || sourceSystemCode === 'outbound' || sourceSystemCode === 'website') {
              // Ingest Lead
              // Upsert customer
              const customerResult = await Deduplicator.upsertCustomer(tx as any, {
                email: row.email,
                fullName: row.fullName,
                phoneRaw: row.phoneRaw,
                phoneNormalized: row.phoneNormalized,
                emailValid: row.emailValid,
                phoneValid: row.phoneValid,
                sourceSystemCode,
                firstSeenAt: row.leadDate,
              });

              // Resolve employee
              const employeeId = await resolveEmployee(tx, row.salesmanName);
              const dateId = resolveDateId(row.leadDate);

              // Find DimService
              const dbService = await tx.dimService.findUnique({
                where: { code: row.serviceCode },
              });

              // Create FactLead
              await tx.factLead.create({
                data: {
                  customerId: customerResult.customer.id,
                  sourceSystemId: sourceSystem.id,
                  serviceId: dbService?.id || null,
                  employeeId,
                  campaignId: null, // can be linked later if campaign details match
                  dateId,
                  projectName: row.projectName,
                  companyName: row.companyName,
                  projectStage: row.projectStage,
                  sectorCode: row.sectorCode,
                  workshopCode: row.workshopCode,
                  leadDate: row.leadDate,
                  emailValid: row.emailValid,
                  phoneValid: row.phoneValid,
                  hasSalesman: !!row.salesmanName,
                  isCrossSourceDup: customerResult.isCrossSourceDup,
                  isInternalDup: !!row.isInternalDup,
                  batchId,
                },
              });

              rowCountCleaned++;
            } else if (sourceSystemCode === 'event') {
              // Ingest Event Participation
              const customerResult = await Deduplicator.upsertCustomer(tx as any, {
                email: row.email,
                fullName: row.fullName,
                phoneRaw: row.phoneRaw,
                phoneNormalized: row.phoneNormalized,
                emailValid: row.emailValid,
                phoneValid: row.phoneValid,
                sourceSystemCode,
                firstSeenAt: row.eventDate,
              });

              // Find or create Event
              let dbEvent = await tx.dimEvent.findFirst({
                where: { name: row.eventName },
              });

              if (!dbEvent) {
                dbEvent = await tx.dimEvent.create({
                  data: {
                    name: row.eventName,
                    eventType: 'workshop',
                    startDate: row.eventDate,
                    endDate: row.eventDate,
                    capacity: 100,
                    isActive: true,
                  },
                });
              }

              const dateId = resolveDateId(row.eventDate);

              // Insert FactEventParticipation
              await tx.factEventParticipation.create({
                data: {
                  customerId: customerResult.customer.id,
                  eventId: dbEvent.id,
                  serviceId: null,
                  dateId,
                  projectStage: row.projectStage,
                  projectNameProvided: row.projectNameProvided,
                  checkedIn: row.checkedIn,
                  checkinMethod: row.checkinMethod,
                  followedUp: row.followedUp,
                  convertedToClient: row.convertedToClient,
                  batchId,
                },
              });

              // Create FactLead as well for this event attendee
              await tx.factLead.create({
                data: {
                  customerId: customerResult.customer.id,
                  sourceSystemId: sourceSystem.id,
                  serviceId: null,
                  dateId,
                  leadDate: row.eventDate,
                  emailValid: row.emailValid,
                  phoneValid: row.phoneValid,
                  isCrossSourceDup: customerResult.isCrossSourceDup,
                  isInternalDup: !!row.isInternalDup,
                  batchId,
                },
              });

              rowCountCleaned++;
            } else if (sourceSystemCode === 'finance') {
              // Ingest Invoice & Payment
              const customerResult = await Deduplicator.upsertCustomer(tx as any, {
                email: row.customerEmail,
                fullName: row.customerEmail.split('@')[0], // Fallback name
                phoneRaw: null,
                phoneNormalized: null,
                emailValid: true,
                phoneValid: false,
                sourceSystemCode,
                firstSeenAt: row.invoiceDate,
              });

              const employeeId = await resolveEmployee(tx, row.employeeName);
              const dateId = resolveDateId(row.invoiceDate);

              const dbService = await tx.dimService.findUnique({
                where: { code: row.serviceCode },
              });

              // Create FactInvoice
              const invoice = await tx.factInvoice.create({
                data: {
                  customerId: customerResult.customer.id,
                  serviceId: dbService?.id || null,
                  employeeId,
                  dateId,
                  invoiceNumber: row.invoiceNumber,
                  amountDzd: row.amountDzd,
                  costDzd: row.costDzd,
                  marginDzd: row.marginDzd,
                  marginPct: row.marginPct,
                  paymentStatus: row.paymentStatus,
                  dueDate: row.dueDate,
                  paidAt: row.paidAt,
                  daysToPayment: row.daysToPayment,
                  isPlaceholder: false, // Ingested via finance file
                  batchId,
                },
              });

              // Transform Payment
              const transformedPayment = PaymentsTransformer.transform(row.data, row.rowNumber);
              if (transformedPayment && invoice) {
                const paymentDateId = resolveDateId(transformedPayment.paidAt);
                await tx.factPayment.create({
                  data: {
                    invoiceId: invoice.id,
                    customerId: customerResult.customer.id,
                    dateId: paymentDateId,
                    amountDzd: transformedPayment.amountDzd,
                    paymentMethod: transformedPayment.paymentMethod,
                    referenceNumber: transformedPayment.referenceNumber,
                    isPlaceholder: false,
                    batchId,
                  },
                });
              }

              rowCountCleaned++;
            } else if (sourceSystemCode === 'crm_pipeline') {
              // Ingest CRM Opportunity
              const customerResult = await Deduplicator.upsertCustomer(tx as any, {
                email: row.customerEmail,
                fullName: row.customerEmail.split('@')[0],
                phoneRaw: null,
                phoneNormalized: null,
                emailValid: true,
                phoneValid: false,
                sourceSystemCode,
                firstSeenAt: row.stageDate,
              });

              const employeeId = await resolveEmployee(tx, row.employeeName);
              const dateId = resolveDateId(row.stageDate);

              const dbService = await tx.dimService.findUnique({
                where: { code: row.serviceCode },
              });

              await tx.factOpportunity.create({
                data: {
                  customerId: customerResult.customer.id,
                  employeeId,
                  serviceId: dbService?.id || null,
                  dateId,
                  fromStatus: row.fromStatus,
                  toStatus: row.toStatus,
                  dealValueDzd: row.dealValueDzd,
                  isWon: row.isWon,
                  isLost: row.isLost,
                  lossReason: row.lossReason,
                  isPlaceholder: false,
                  batchId,
                },
              });

              rowCountCleaned++;
            } else if (sourceSystemCode === 'project') {
              // Ingest Project
              // First find or create DimProject
              let dbProject = await tx.dimProject.findUnique({
                where: { externalId: row.projectName }, // We can use project name as externalId or fallback
              });

              if (!dbProject) {
                dbProject = await tx.dimProject.create({
                  data: {
                    externalId: row.projectName,
                    name: row.projectName,
                    serviceCode: row.serviceCode,
                    status: row.status,
                    plannedStartDate: row.plannedStartDate,
                    plannedEndDate: row.plannedEndDate,
                    actualStartDate: row.actualStartDate,
                    actualEndDate: row.actualEndDate,
                    isActive: true,
                  },
                });
              } else {
                dbProject = await tx.dimProject.update({
                  where: { id: dbProject.id },
                  data: {
                    status: row.status,
                    actualStartDate: row.actualStartDate || dbProject.actualStartDate,
                    actualEndDate: row.actualEndDate || dbProject.actualEndDate,
                  },
                });
              }

              const employeeId = await resolveEmployee(tx, row.employeeName);
              const dateId = resolveDateId(row.actualEndDate || row.plannedEndDate || new Date());

              // Create Project Activity
              await tx.factProjectActivity.create({
                data: {
                  projectId: dbProject.id,
                  employeeId,
                  dateId,
                  activityType: row.activityType,
                  plannedEndDate: row.plannedEndDate,
                  actualEndDate: row.actualEndDate,
                  delayDays: row.delayDays,
                  completionPct: row.completionPct,
                  satisfactionScore: row.satisfactionScore,
                  isOnTime: row.isOnTime,
                  isDelivered: row.isDelivered,
                  isPlaceholder: false,
                  batchId,
                },
              });

              rowCountCleaned++;
            }
          }
        }
      });

      // 7. Recompute materialized KPIs (for our app, KPIs are computed on the fly via KPI services, so no need for DB materialized views refresh here, but we can clear any cache if implemented)
      this.emitProgress(batchId, 'Chargement', 90, 'Finalisation du traitement...');

      // 8. Update IngestionBatch status
      const duration = Date.now() - startTime;
      await prisma.ingestionBatch.update({
        where: { id: batchId },
        data: {
          status: rowCountRejected === rowCountRaw ? 'failed' : (rowCountRejected > 0 ? 'partial' : 'success'),
          rowCountRaw,
          rowCountCleaned,
          rowCountRejected,
          rowCountDuplicate,
          errorDetails: allErrors as any,
          processingMs: duration,
          completedAt: new Date(),
        },
      });

      // Log audit
      await prisma.auditLog.create({
        data: {
          userId: uploadedBy,
          action: 'ingest',
          resource: 'batch',
          resourceId: batchId,
          metadata: { filename, sourceSystemCode, rowCountRaw, rowCountCleaned, rowCountRejected },
        },
      });

      logger.info(`ETL job completed successfully for batch ${batchId} in ${duration}ms`);
      this.emitProgress(batchId, 'Terminé', 100, 'Importation terminée avec succès.');
    } catch (err: any) {
      const duration = Date.now() - startTime;
      logger.error({ err }, `ETL job failed for batch ${batchId}`);

      await prisma.ingestionBatch.update({
        where: { id: batchId },
        data: {
          status: 'failed',
          errorDetails: [{ row: 0, field: 'file', issue: 'fatal_processing_error', rawValue: err.message, action: 'rejected' }] as any,
          processingMs: duration,
          completedAt: new Date(),
        },
      });

      this.emitProgress(batchId, 'Terminé', 100, `Échec du traitement: ${err.message}`);
    } finally {
      // Clean up uploaded file
      try {
        if (fs.existsSync(filePath)) {
          fs.unlinkSync(filePath);
        }
      } catch (e) {
        logger.error({ e }, 'Failed to delete temporary file');
      }
    }
  }
}
