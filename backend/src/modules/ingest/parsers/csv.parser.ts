import Papa from 'papaparse';
import { ParseResult, RawRow } from './parser.types';

export class CsvParser {
  static parse(buffer: Buffer): ParseResult {
    const csvString = buffer.toString('utf8');

    // Use transformHeader to trim header names (trimHeaders option removed in types)
    const parsed = Papa.parse<Record<string, any>>(csvString, {
      header: true,
      skipEmptyLines: 'greedy',
      transformHeader: (h: string) => (h ? h.trim() : h),
    }) as Papa.ParseResult<Record<string, any>>;

    if (parsed && parsed.errors && parsed.errors.length > 0 && parsed.data.length === 0) {
      throw new Error(`Failed to parse CSV: ${parsed.errors[0].message}`);
    }

    const headers = (parsed && parsed.meta && parsed.meta.fields) || [];
    const rows: RawRow[] = (parsed.data || []).map((row: Record<string, any>, idx: number) => ({
      // Row number in human terms (1-based, plus 1 for the header)
      rowNumber: idx + 2,
      data: row,
    }));

    return { rows, headers };
  }
}
