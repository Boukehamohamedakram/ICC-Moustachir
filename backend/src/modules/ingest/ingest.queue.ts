import Queue from 'bull';
import { env } from '../../config/env';
import { logger } from '../../shared/logger';
import { EtlOrchestrator } from '../etl/etl.orchestrator';

// Initialize the Ingest Queue using Bull
export const ingestQueue = new Queue('ingest', env.REDIS_URL, {
  defaultJobOptions: {
    removeOnComplete: true,
    removeOnFail: false,
    timeout: 5 * 60 * 1000, // 5 minutes timeout
  },
});

// Process jobs
ingestQueue.process(async (job) => {
  const { batchId, filePath, filename, sourceSystemCode, uploadedBy } = job.data;
  logger.info(`Starting background queue processing for batch: ${batchId}`);

  try {
    await EtlOrchestrator.processJob(batchId, filePath, filename, sourceSystemCode, uploadedBy);
  } catch (err: any) {
    logger.error({ err }, `Error processing job ${job.id}`);
    throw err;
  }
});

ingestQueue.on('completed', (job) => {
  logger.info(`Queue job ${job.id} completed successfully`);
});

ingestQueue.on('failed', (job, err) => {
  logger.error({ err }, `Queue job ${job.id} failed`);
});
