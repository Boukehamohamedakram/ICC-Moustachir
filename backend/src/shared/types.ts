export interface JWTPayload {
  userId: string;
  email: string;
  role: string;
  departmentId: string | null;
}

declare global {
  namespace Express {
    interface Request {
      user?: JWTPayload;
    }
  }
}
