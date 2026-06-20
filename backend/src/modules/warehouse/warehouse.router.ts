import { Router, Request, Response, NextFunction } from 'express';
import { requireAuth, requireRole } from '../../middleware/auth';
import { WarehouseService } from './warehouse.service';

const router = Router();

// GET /api/warehouse/customers
router.get(
  '/customers',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const page = parseInt(req.query.page as string, 10) || 1;
      const limit = parseInt(req.query.limit as string, 10) || 10;
      const source = req.query.source as string;
      const service = req.query.service as string;
      const stage = req.query.stage as string;
      const search = req.query.search as string;

      const result = await WarehouseService.getCustomers({ page, limit, source, service, stage, search });
      res.json({ success: true, data: result.data, meta: result.meta });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/warehouse/customers/:id
router.get(
  '/customers/:id',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const result = await WarehouseService.getCustomerById(req.params.id);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/warehouse/customers/:id/timeline
router.get(
  '/customers/:id/timeline',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const result = await WarehouseService.getCustomerTimeline(req.params.id);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/warehouse/leads
router.get(
  '/leads',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const page = parseInt(req.query.page as string, 10) || 1;
      const limit = parseInt(req.query.limit as string, 10) || 10;
      const source = req.query.source as string;
      const service = req.query.service as string;
      const salesmanId = req.query.salesmanId as string;

      const result = await WarehouseService.getLeads({ page, limit, source, service, salesmanId });
      res.json({ success: true, data: result.data, meta: result.meta });
    } catch (err) {
      next(err);
    }
  }
);

export default router;
