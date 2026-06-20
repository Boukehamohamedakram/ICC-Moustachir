import { Router, Request, Response, NextFunction } from 'express';
import { requireAuth, requireRole } from '../../middleware/auth';
import { KpiService } from './kpi.service';
import { KPI_CATALOG, SEGMENTS } from './kpi.catalog';

const router = Router();

// Helper to parse date params
const parseDateRange = (req: Request) => {
  const fromStr = req.query.from as string;
  const toStr = req.query.to as string;

  // Default to past 30 days if not provided
  const to = toStr ? new Date(toStr) : new Date();
  const from = fromStr ? new Date(fromStr) : new Date(to.getTime() - 30 * 24 * 60 * 60 * 1000);

  if (isNaN(from.getTime()) || isNaN(to.getTime())) {
    throw { status: 400, message: 'Invalid date formats for from/to' };
  }

  return { from, to };
};

// GET /api/kpi/executive
router.get(
  '/executive',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await KpiService.getExecutiveKpis(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/kpi/commercial
router.get(
  '/commercial',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'salesman', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const employeeId = req.query.employeeId as string;

      // Salesman role guard: can only view own data
      if (req.user?.role === 'salesman' && req.user.userId !== employeeId) {
        res.status(403).json({ success: false, error: 'Forbidden: Can only view own commercial statistics' });
        return;
      }

      const result = await KpiService.getCommercialKpis(from, to, employeeId);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/kpi/marketing
router.get(
  '/marketing',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await KpiService.getMarketingKpis(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/kpi/finance
router.get(
  '/finance',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await KpiService.getFinanceKpis(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/kpi/project
router.get(
  '/project',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await KpiService.getProjectKpis(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/kpi/event
router.get(
  '/event',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await KpiService.getEventKpis(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

export default router;

// Catalog endpoint: returns the 4 enforced segments and KPI catalog
router.get(
  '/catalog',
  requireAuth,
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      res.json({ success: true, data: { segments: SEGMENTS, catalog: KPI_CATALOG } });
    } catch (err) {
      next(err);
    }
  }
);
