import bcrypt from 'bcrypt';
import jwt from 'jsonwebtoken';
import { prisma } from '../../shared/prisma';
import { env } from '../../config/env';
import { LoginInput } from './auth.schema';
import { JWTPayload } from '../../shared/types';

export class AuthService {
  static async login(input: LoginInput, ipAddress?: string) {
    const user = await prisma.user.findUnique({
      where: { email: input.email },
    });

    if (!user || !user.isActive) {
      throw { status: 401, message: 'Invalid credentials or inactive account' };
    }

    const isMatch = await bcrypt.compare(input.password, user.passwordHash);
    if (!isMatch) {
      throw { status: 401, message: 'Invalid credentials' };
    }

    // Update last login
    await prisma.user.update({
      where: { id: user.id },
      data: { lastLoginAt: new Date() },
    });

    const payload: JWTPayload = {
      userId: user.id,
      email: user.email,
      role: user.role,
      departmentId: user.departmentId,
    };

    const token = jwt.sign(payload, env.JWT_SECRET as any, {
      expiresIn: env.JWT_EXPIRES_IN,
    } as any);

    // Refresh token
    const refreshToken = jwt.sign(payload, env.JWT_SECRET as any, {
      expiresIn: '7d',
    } as any);

    // Log audit event
    await prisma.auditLog.create({
      data: {
        userId: user.id,
        action: 'login',
        resource: 'user',
        resourceId: user.id,
        ipAddress,
        metadata: { email: user.email },
      },
    });

    return {
      token,
      refreshToken,
      user: {
        id: user.id,
        email: user.email,
        name: user.name,
        role: user.role,
        departmentId: user.departmentId,
      },
    };
  }

  static async logout(userId: string, ipAddress?: string) {
    await prisma.auditLog.create({
      data: {
        userId,
        action: 'logout',
        resource: 'user',
        resourceId: userId,
        ipAddress,
      },
    });
    return { success: true };
  }

  static async refresh(refreshToken: string) {
    try {
      const decoded = jwt.verify(refreshToken, env.JWT_SECRET) as JWTPayload;
      const user = await prisma.user.findUnique({
        where: { id: decoded.userId },
      });

      if (!user || !user.isActive) {
        throw new Error('User not found or inactive');
      }

      const payload: JWTPayload = {
        userId: user.id,
        email: user.email,
        role: user.role,
        departmentId: user.departmentId,
      };

      const token = jwt.sign(payload, env.JWT_SECRET as any, {
        expiresIn: env.JWT_EXPIRES_IN,
      } as any);

      const newRefreshToken = jwt.sign(payload, env.JWT_SECRET as any, {
        expiresIn: '7d',
      } as any);

      return { token, refreshToken: newRefreshToken };
    } catch (err) {
      throw { status: 401, message: 'Invalid or expired refresh token' };
    }
  }
}
