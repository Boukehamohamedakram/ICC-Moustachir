export interface RawRow {
  rowNumber: number;
  data: Record<string, any>;
}

export interface ParseResult {
  rows: RawRow[];
  headers: string[];
}
