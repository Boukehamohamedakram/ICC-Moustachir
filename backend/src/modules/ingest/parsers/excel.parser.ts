import * as XLSX from 'xlsx';
import { RawRow } from './parser.types';

export interface ExcelSheetResult {
  sheetName: string;
  rows: RawRow[];
  headers: string[];
}

export class ExcelParser {
  static parse(buffer: Buffer): ExcelSheetResult[] {
    const workbook = XLSX.read(buffer, { type: 'buffer', cellDates: true });
    const results: ExcelSheetResult[] = [];

    for (const sheetName of workbook.SheetNames) {
      const sheet = workbook.Sheets[sheetName];
      // Convert sheet to json. defval: null or empty string, raw: true to get values
      const rawData = XLSX.utils.sheet_to_json<Record<string, any>>(sheet, {
        defval: '',
        header: 1, // Get raw arrays to parse headers manually
      });

      if (rawData.length === 0) continue;

      const rawHeaders = rawData[0] as any[];
      const headers = rawHeaders.map((h) => String(h || '').trim());

      const rows: RawRow[] = [];
      for (let i = 1; i < rawData.length; i++) {
        const rowArr = rawData[i] as any[];
        if (!rowArr || rowArr.length === 0) continue;

        // Skip rows that are completely empty
        const isRowEmpty = rowArr.every(cell => cell === '' || cell === null || cell === undefined);
        if (isRowEmpty) continue;

        const rowData: Record<string, any> = {};
        headers.forEach((header, index) => {
          if (header) {
            rowData[header] = rowArr[index] !== undefined ? rowArr[index] : '';
          }
        });

        rows.push({
          rowNumber: i + 1, // 1-based index (header is 1)
          data: rowData,
        });
      }

      results.push({
        sheetName,
        rows,
        headers,
      });
    }

    return results;
  }
}
