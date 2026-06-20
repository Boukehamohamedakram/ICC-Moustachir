import * as fs from 'fs';
import * as path from 'path';

export function scanMaterializedViews(projectRoot: string) {
  const migrationsPath = path.join(projectRoot, 'migrations', '01_schema.sql');
  if (!fs.existsSync(migrationsPath)) return [];
  const sql = fs.readFileSync(migrationsPath, 'utf8');
  const re = /CREATE\s+MATERIALIZED\s+VIEW\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z0-9_]+)/gmi;
  const views: string[] = [];
  let m;
  while ((m = re.exec(sql)) !== null) {
    views.push(m[1]);
  }
  return views;
}

if (require.main === module) {
  const root = process.cwd();
  console.log('Materialized views found:', scanMaterializedViews(root));
}
