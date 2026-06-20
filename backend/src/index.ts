import express from 'express';
import http from 'http';
import { Server } from 'socket.io';
import cors from 'cors';
import { env } from './config/env';
import { logger } from './shared/logger';
import { requestLogger } from './middleware/requestLogger';
import { errorHandler } from './middleware/errorHandler';

// Import routers
import authRouter from './modules/auth/auth.router';
import ingestRouter from './modules/ingest/ingest.router';
import kpiRouter from './modules/kpi/kpi.router';
import dashboardRouter from './modules/dashboard/dashboard.router';
import warehouseRouter from './modules/warehouse/warehouse.router';
import adminRouter from './modules/admin/admin.router';

// Import ETL progress setter
import { EtlOrchestrator } from './modules/etl/etl.orchestrator';

const app = express();
const server = http.createServer(app);

// Initialize Socket.io
const io = new Server(server, {
  cors: {
    origin: '*',
    methods: ['GET', 'POST', 'PUT', 'DELETE'],
  },
});

// Configure ETL orchestrator to emit real-time updates via Socket.io
EtlOrchestrator.setSocketEmitter((event, data) => {
  io.emit(event, data);
});

io.on('connection', (socket) => {
  logger.info(`Socket client connected: ${socket.id}`);
  socket.on('disconnect', () => {
    logger.info(`Socket client disconnected: ${socket.id}`);
  });
});

// Middlewares
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(requestLogger);

// API Routes
app.use('/api/auth', authRouter);
app.use('/api/ingest', ingestRouter);
app.use('/api/kpi', kpiRouter);
app.use('/api/dashboard', dashboardRouter);
app.use('/api/warehouse', warehouseRouter);
app.use('/api/admin', adminRouter);

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'OK', env: env.NODE_ENV, timestamp: new Date().toISOString() });
});

// Global Error Handler
app.use(errorHandler);

// Start Server
const port = env.PORT;
server.listen(port, () => {
  logger.info(`🚀 Moustachir Analytics DWH API listening on port ${port} in ${env.NODE_ENV} mode`);
});

// Graceful Shutdown
process.on('SIGTERM', () => {
  logger.info('SIGTERM received. Shutting down gracefully...');
  server.close(() => {
    logger.info('Process terminated.');
    process.exit(0);
  });
});
