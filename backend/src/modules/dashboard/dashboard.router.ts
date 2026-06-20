import { Router, Request, Response, NextFunction } from 'express';
import { requireAuth, requireRole } from '../../middleware/auth';
import { DashboardService } from './dashboard.service';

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

// GET /api/dashboard/executive
router.get(
  '/executive',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await DashboardService.getExecutiveDashboard(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/dashboard/commercial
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
        // Find salesman record
        const salesman = await DashboardService.getCommercialDashboard(from, to, req.user.userId);
        res.json({ success: true, data: salesman });
        return;
      }

      const result = await DashboardService.getCommercialDashboard(from, to, employeeId);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/dashboard/marketing
router.get(
  '/marketing',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await DashboardService.getMarketingDashboard(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/dashboard/finance
router.get(
  '/finance',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await DashboardService.getFinanceDashboard(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/dashboard/project
router.get(
  '/project',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await DashboardService.getProjectDashboard(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

// GET /api/dashboard/event
router.get(
  '/event',
  requireAuth,
  requireRole(['admin', 'manager', 'analyst', 'viewer']),
  async (req: Request, res: Response, next: NextFunction) => {
    try {
      const { from, to } = parseDateRange(req);
      const result = await DashboardService.getEventDashboard(from, to);
      res.json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  }
);

export default router;
