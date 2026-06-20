import { PrismaClient } from '@prisma/client';

export interface CustomerUpsertInput {
  email: string;
  fullName: string;
  phoneRaw?: string | null;
  phoneNormalized?: string | null;
  emailValid: boolean;
  phoneValid: boolean;
  sourceSystemCode: string;
  firstSeenAt: Date;
}

export class Deduplicator {
  /**
   * Marks in-batch duplicates by email.
   * Keeps the first occurrence and marks subsequent ones as isInternalDup=true.
   */
  static markInternalDuplicates<T extends { email?: string; isInternalDup?: boolean }>(rows: T[]): T[] {
    const seenEmails = new Set<string>();

    return rows.map((row) => {
      if (!row.email) {
        row.isInternalDup = false;
        return row;
      }

      const emailKey = row.email.trim().toLowerCase();
      if (seenEmails.has(emailKey)) {
        row.isInternalDup = true;
      } else {
        seenEmails.add(emailKey);
        row.isInternalDup = false;
      }
      return row;
    });
  }

  /**
   * Performs cross-existing deduplication and customer record upsert.
   * Updates lastSeenAt, sourceCount, multiChannel flags, and returns the DimCustomer id.
   */
  static async upsertCustomer(
    tx: Omit<PrismaClient, '$connect' | '$disconnect' | '$on' | '$transaction' | '$use'>,
    input: CustomerUpsertInput
  ) {
    const cleanEmail = input.email.trim().toLowerCase();

    // Check if customer already exists in DB
    const existing = await tx.dimCustomer.findUnique({
      where: { email: cleanEmail },
    });

    if (existing) {
      // Parse current channel flags
      let channelFlags: Record<string, boolean> = {};
      try {
        channelFlags = typeof existing.channelFlags === 'string'
          ? JSON.parse(existing.channelFlags)
          : (existing.channelFlags as Record<string, boolean>) || {};
      } catch (e) {
        channelFlags = {};
      }

      // Check if new source is different
      const isNewSource = !channelFlags[input.sourceSystemCode];
      channelFlags[input.sourceSystemCode] = true;

      const multiChannel = existing.multiChannel || isNewSource && Object.keys(channelFlags).length > 1;
      const sourceCount = existing.sourceCount + (isNewSource ? 1 : 0);

      // Determine if contact details should be updated/standardized
      const updatedCustomer = await tx.dimCustomer.update({
        where: { id: existing.id },
        data: {
          lastSeenAt: input.firstSeenAt > existing.lastSeenAt ? input.firstSeenAt : existing.lastSeenAt,
          sourceCount,
          multiChannel,
          channelFlags: channelFlags as any,
          phoneRaw: input.phoneRaw || existing.phoneRaw,
          phoneNormalized: input.phoneNormalized || existing.phoneNormalized,
          emailValid: input.emailValid,
          isValidContact: input.emailValid || (input.phoneNormalized ? true : false),
          fullName: input.fullName || existing.fullName,
        },
      });

      return {
        customer: updatedCustomer,
        isCrossSourceDup: isNewSource, // If customer exists under a different source system
      };
    } else {
      // New Customer
      const channelFlags = { [input.sourceSystemCode]: true };
      const newCustomer = await tx.dimCustomer.create({
        data: {
          email: cleanEmail,
          fullName: input.fullName,
          phoneRaw: input.phoneRaw || null,
          phoneNormalized: input.phoneNormalized || null,
          emailValid: input.emailValid,
          firstSource: input.sourceSystemCode,
          firstSeenAt: input.firstSeenAt,
          lastSeenAt: input.firstSeenAt,
          sourceCount: 1,
          multiChannel: false,
          channelFlags: channelFlags as any,
          isValidContact: input.emailValid || (input.phoneNormalized ? true : false),
        },
      });

      return {
        customer: newCustomer,
        isCrossSourceDup: false,
      };
    }
  }
}
