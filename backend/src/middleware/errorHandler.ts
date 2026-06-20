import { Request, Response, NextFunction } from 'express';
import { logger } from '../shared/logger';

export const errorHandler = (
  err: any,
  req: Request,
  res: Response,
  next: NextFunction
) => {
  const status = err.status || err.statusCode || 500;
  const message = err.message || 'Internal Server Error';

  logger.error(
    {
      err: {
        message: err.message,
        stack: err.stack,
        ...err,
      },
      request: {
        method: req.method,
        url: req.originalUrl,
        body: req.body,
        query: req.query,
      },
    },
    'Uncaught route error'
  );

  res.status(status).json({
    success: false,
    error: message,
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack }),
  });
};
