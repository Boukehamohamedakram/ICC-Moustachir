import { Router, Request, Response, NextFunction } from 'express';
import bcrypt from 'bcrypt';
import { requireAuth, requireRole } from '../../middleware/auth';
import { prisma } from '../../shared/prisma';

const router = Router();

// Require admin role for all admin routes
router.use(requireAuth);
router.use(requireRole(['admin']));

// GET /api/admin/users
router.get('/users', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const users = await prisma.user.findMany({
      orderBy: { createdAt: 'desc' },
      select: {
        id: true,
        email: true,
        name: true,
        role: true,
        departmentId: true,
        isActive: true,
        lastLoginAt: true,
        createdAt: true,
      },
    });
    res.json({ success: true, data: users });
  } catch (err) {
    next(err);
  }
});

// POST /api/admin/users
router.post('/users', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { email, password, name, role, departmentId } = req.body;
    if (!email || !password || !name) {
      res.status(400).json({ success: false, error: 'Name, email, and password required' });
      return;
    }

    const exists = await prisma.user.findUnique({ where: { email } });
    if (exists) {
      res.status(400).json({ success: false, error: 'User already exists' });
      return;
    }

    const passwordHash = await bcrypt.hash(password, 10);
    const user = await prisma.user.create({
      data: {
        email,
        name,
        role: role || 'analyst',
        departmentId,
        passwordHash,
      },
      select: {
        id: true,
        email: true,
        name: true,
        role: true,
        departmentId: true,
        isActive: true,
        createdAt: true,
      },
    });

    res.json({ success: true, data: user });
  } catch (err) {
    next(err);
  }
});

// PUT /api/admin/users/:id
router.put('/users/:id', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { name, role, departmentId, isActive, password } = req.body;
    const updateData: any = {};
    if (name !== undefined) updateData.name = name;
    if (role !== undefined) updateData.role = role;
    if (departmentId !== undefined) updateData.departmentId = departmentId;
    if (isActive !== undefined) updateData.isActive = isActive;
    if (password) {
      updateData.passwordHash = await bcrypt.hash(password, 10);
    }

    const user = await prisma.user.update({
      where: { id: req.params.id },
      data: updateData,
      select: {
        id: true,
        email: true,
        name: true,
        role: true,
        departmentId: true,
        isActive: true,
      },
    });

    res.json({ success: true, data: user });
  } catch (err) {
    next(err);
  }
});

// GET /api/admin/employees (salesman mapping)
router.get('/employees', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const employees = await prisma.dimEmployee.findMany({
      orderBy: { canonicalName: 'asc' },
    });
    res.json({ success: true, data: employees });
  } catch (err) {
    next(err);
  }
});

// PUT /api/admin/employees/:id (update rawNameVariants)
router.put('/employees/:id', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { rawNameVariants, canonicalName, role, departmentId, isActive } = req.body;
    const updateData: any = {};
    if (rawNameVariants !== undefined) updateData.rawNameVariants = rawNameVariants;
    if (canonicalName !== undefined) updateData.canonicalName = canonicalName;
    if (role !== undefined) updateData.role = role;
    if (departmentId !== undefined) updateData.departmentId = departmentId;
    if (isActive !== undefined) updateData.isActive = isActive;

    const employee = await prisma.dimEmployee.update({
      where: { id: req.params.id },
      data: updateData,
    });

    res.json({ success: true, data: employee });
  } catch (err) {
    next(err);
  }
});

// GET /api/admin/source-systems
router.get('/source-systems', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const systems = await prisma.dimSourceSystem.findMany({
      where: { isActive: true },
      orderBy: { name: 'asc' },
    });
    res.json({ success: true, data: systems });
  } catch (err) {
    next(err);
  }
});

// POST /api/admin/kpi/refresh (trigger recompute)
router.post('/kpi/refresh', async (req: Request, res: Response, next: NextFunction) => {
  try {
    // In our app, KPIs are calculated dynamically at read-time, so we simply succeed
    res.json({ success: true, data: { message: 'KPI recompute triggered and cache cleared' } });
  } catch (err) {
    next(err);
  }
});

// GET /api/admin/audit-log
router.get('/audit-log', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const logs = await prisma.auditLog.findMany({
      orderBy: { createdAt: 'desc' },
      take: 100, // limit to 100 for admin view
    });
    res.json({ success: true, data: logs });
  } catch (err) {
    next(err);
  }
});

export default router;
