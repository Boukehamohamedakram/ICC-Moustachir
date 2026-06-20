import { Router, Request, Response, NextFunction } from 'express';
import multer from 'multer';
import { requireAuth, requireRole } from '../../middleware/auth';
import { IngestService } from './ingest.service';
import { batchQuerySchema } from './ingest.schema';

const router = Router();
const upload = multer({
  limits: { fileSize: 50 * 1024 * 1024 }, // 50MB
});

// POST /api/ingest/upload
router.post(
  '/upload',
  requireAuth,
  requireRole(['admin', 'analyst']),
  upload.single('file'),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const file = req.file;
      const { sourceSystemCode } = req.body;

      if (!file) {
        res.status(400).json({ success: false, error: 'Fichier requis (multipart file)' });
        return;
      }
      if (!sourceSystemCode) {
        res.status(400).json({ success: false, error: 'Code du système source requis' });
        return;
      }

      const userId = req.user?.userId || 'unknown';
      const result = await IngestService.uploadFile(file, sourceSystemCode, userId);

      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/ingest/batches
router.get(
  '/batches',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const validated = batchQuerySchema.parse(req.query);
      const result = await IngestService.getBatches(validated);
      res.json({
        success: true,
        data: result.data,
        meta: result.meta,
      });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/ingest/batches/:id
router.get(
  '/batches/:id',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const result = await IngestService.getBatchById(req.params.id);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// POST /api/ingest/batches/:id/retry
router.post(
  '/batches/:id/retry',
  requireAuth,
  requireRole(['admin', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const userId = req.user?.userId || 'unknown';
      const result = await IngestService.retryBatch(req.params.id, userId);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/ingest/batches/:id/errors (CSV Download)
router.get(
  '/batches/:id/errors',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const csv = await IngestService.exportErrorReport(req.params.id);
      res.setHeader('Content-Type', 'text/csv');
      res.setHeader('Content-Disposition', `attachment; filename=errors_batch_${req.params.id}.csv`);
      res.status(200).send(csv);
    } catch (err) {
      next(err);
    }
  }
);

export default router;
