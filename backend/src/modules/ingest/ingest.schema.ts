import { z } from 'zod';

export const batchQuerySchema = z.object({
  page: z.string().optional().transform((val) => (val ? parseInt(val, 10) : 1)),
  limit: z.string().optional().transform((val) => (val ? parseInt(val, 10) : 10)),
  status: z.string().optional(),
  sourceSystemId: z.string().optional(),
});

export type BatchQuery = z.infer<typeof batchQuerySchema>;
