import * as fs from 'fs';
import * as path from 'path';

const targetPath = path.join(__dirname, 'target_schema.json');
const migrationsPath = path.join(process.cwd(), 'migrations', '01_schema.sql');

function loadTarget() {
  if (!fs.existsSync(targetPath)) return null;
  return JSON.parse(fs.readFileSync(targetPath, 'utf8'));
}

function scanTables() {
  if (!fs.existsSync(migrationsPath)) return [];
  const sql = fs.readFileSync(migrationsPath, 'utf8');
  const re = /CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Z0-9_]+)/gmi;
  const tables: string[] = [];
  let m;
  while ((m = re.exec(sql)) !== null) {
    tables.push(m[1]);
  }
  return tables;
}

function scanMaterializedViews() {
  if (!fs.existsSync(migrationsPath)) return [];
  const sql = fs.readFileSync(migrationsPath, 'utf8');
  const re = /CREATE\s+MATERIALIZED\s+VIEW\s+(?:IF\s+NOT\s+EXISTS\s+)?([A-Z0-9_]+)/gmi;
  const views: string[] = [];
  let m;
  while ((m = re.exec(sql)) !== null) {
    views.push(m[1]);
  }
  return views;
}

function generate() {
  const target = loadTarget();
  const tables = scanTables();
  const views = scanMaterializedViews();

  const facts = target?.facts?.map((f: any) => f.name.toUpperCase()) || [];
  const dims = target?.dimensions?.map((d: any) => d.name.toUpperCase()) || [];

  const missingFacts = facts.filter((f: string) => !tables.includes(f) && !views.includes(f));
  const missingDims = dims.filter((d: string) => !tables.includes(d));

  const planLines: string[] = [];
  planLines.push('# Migration Plan (Reality → Target)');
  planLines.push('');
  planLines.push('Detected tables:');
  tables.forEach(t => planLines.push(`- ${t}`));
  planLines.push('');
  planLines.push('Detected materialized views:');
  views.forEach(v => planLines.push(`- ${v}`));
  planLines.push('');
  planLines.push('Missing facts to create:');
  missingFacts.forEach((mf: string) => planLines.push(`- ${mf}`));
  planLines.push('');
  planLines.push('Missing dimension tables to create:');
  missingDims.forEach((md: string) => planLines.push(`- ${md}`));

  const outPath = path.join(process.cwd(), 'docs', 'migration_plan.md');
  fs.writeFileSync(outPath, planLines.join('\n'));
  console.log('Migration plan written to', outPath);
}

if (require.main === module) {
  generate();
}
