import { PrismaClient } from '@prisma/client';
import * as bcrypt from 'bcrypt';

const prisma = new PrismaClient();

async function main() {
  console.log('Seeding dimensions and users...');

  // 1. Seed Source Systems
  const sourceSystems = [
    { code: 'marketing_campaign', name: 'Campagnes Marketing', type: 'paid', medium: 'digital' },
    { code: 'event', name: 'Événements Terrain', type: 'organic', medium: 'physical' },
    { code: 'outbound', name: 'Prospection Outbound', type: 'outbound', medium: 'digital' },
    { code: 'website', name: 'Site Web', type: 'organic', medium: 'digital' },
    { code: 'finance', name: 'Système Finance', type: 'internal', medium: 'digital' },
    { code: 'crm_pipeline', name: 'CRM Pipeline', type: 'internal', medium: 'digital' },
  ];

  for (const ss of sourceSystems) {
    await prisma.dimSourceSystem.upsert({
      where: { code: ss.code },
      update: ss,
      create: ss,
    });
  }
  console.log('Source systems seeded.');

  // 2. Seed Services
  const services = [
    { code: 'com', name: 'Moustachir COM', category: 'B2B', targetAudience: 'Entreprises', avgDealValueDzd: 1000000, sortOrder: 1 },
    { code: 'academy', name: 'Moustachir Academy', category: 'Mixed', targetAudience: 'Professionnels', avgDealValueDzd: 150000, sortOrder: 2 },
    { code: 'consulting', name: 'Moustachir Consulting', category: 'B2B', targetAudience: 'PME/PMI', avgDealValueDzd: 2500000, sortOrder: 3 },
    { code: 'rentabilite', name: 'Moustachir Rentabilité', category: 'B2B', targetAudience: 'Entreprises', avgDealValueDzd: 800000, sortOrder: 4 },
    { code: 'idarati', name: 'Idarati', category: 'B2B', targetAudience: 'Administrations', avgDealValueDzd: 500000, sortOrder: 5 },
    { code: 'unknown', name: 'Inconnu', category: 'Mixed', targetAudience: 'Tous', avgDealValueDzd: 0, sortOrder: 99 },
  ];

  for (const s of services) {
    await prisma.dimService.upsert({
      where: { code: s.code },
      update: s,
      create: s,
    });
  }
  console.log('Services seeded.');

  // 3. Seed Departments
  const departments = [
    { code: 'sales', name: 'Ventes', type: 'sales' },
    { code: 'marketing', name: 'Marketing', type: 'marketing' },
    { code: 'finance', name: 'Finance', type: 'finance' },
    { code: 'ops', name: 'Opérations', type: 'ops' },
    { code: 'hr', name: 'Ressources Humaines', type: 'hr' },
  ];

  const deptMap: { [key: string]: string } = {};
  for (const d of departments) {
    const record = await prisma.dimDepartment.upsert({
      where: { code: d.code },
      update: d,
      create: d,
    });
    deptMap[d.code] = record.id;
  }
  console.log('Departments seeded.');

  // 4. Seed Employees
  const employees = [
    {
      externalId: 'emp_unassigned',
      canonicalName: 'Unassigned',
      rawNameVariants: ['unassigned', 'non assigné', 'inconnu', 'unknown', 'sans commercial'],
      role: 'ops',
      departmentId: deptMap['ops'],
    },
    {
      externalId: 'emp_amine',
      canonicalName: 'Amine',
      rawNameVariants: ['amine', 'amine bensalem', 'a. bensalem', 'bensalem amine'],
      role: 'salesman',
      departmentId: deptMap['sales'],
    },
    {
      externalId: 'emp_karim',
      canonicalName: 'Karim',
      rawNameVariants: ['karim', 'karim belhadj', 'k. belhadj', 'belhadj karim'],
      role: 'salesman',
      departmentId: deptMap['sales'],
    },
    {
      externalId: 'emp_sofia',
      canonicalName: 'Sofia',
      rawNameVariants: ['sofia', 'sofia meziane', 's. meziane', 'meziane sofia'],
      role: 'salesman',
      departmentId: deptMap['sales'],
    },
  ];

  for (const e of employees) {
    await prisma.dimEmployee.upsert({
      where: { canonicalName: e.canonicalName },
      update: e,
      create: e,
    });
  }
  console.log('Employees seeded.');

  // 5. Seed Users
  const demoUsers = [
    { email: 'admin@moustachir.dz', name: 'Administrateur', role: 'admin', departmentId: deptMap['ops'] },
    { email: 'manager@moustachir.dz', name: 'Directeur Général', role: 'manager', departmentId: deptMap['ops'] },
    { email: 'analyst@moustachir.dz', name: 'Analyste BI', role: 'analyst', departmentId: deptMap['ops'] },
    { email: 'salesman@moustachir.dz', name: 'Commercial Amine', role: 'salesman', departmentId: deptMap['sales'] },
    { email: 'viewer@moustachir.dz', name: 'Lecteur simple', role: 'viewer', departmentId: deptMap['marketing'] },
  ];

  const passwordHash = await bcrypt.hash('admin_password_2026', 10);
  for (const u of demoUsers) {
    await prisma.user.upsert({
      where: { email: u.email },
      update: {
        name: u.name,
        role: u.role,
        departmentId: u.departmentId,
        passwordHash,
      },
      create: {
        email: u.email,
        name: u.name,
        role: u.role,
        departmentId: u.departmentId,
        passwordHash,
      },
    });
  }
  console.log('Users seeded.');

  // 6. Seed DimDate (from 2025-01-01 to 2027-12-31)
  console.log('Generating date dimension data...');
  const startDate = new Date('2025-01-01T00:00:00Z');
  const endDate = new Date('2027-12-31T00:00:00Z');
  const dateRecords = [];

  const frenchMonths = [
    'Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin',
    'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre'
  ];
  const frenchDays = [
    'Dimanche', 'Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi'
  ];

  // Helper to get ISO week number
  const getISOWeek = (date: Date): number => {
    const tempDate = new Date(date.valueOf());
    const dayNum = (date.getUTCDay() + 6) % 7;
    tempDate.setUTCDate(tempDate.getUTCDate() - dayNum + 3);
    const firstThursday = tempDate.valueOf();
    tempDate.setUTCMonth(0, 1);
    if (tempDate.getUTCDay() !== 4) {
      tempDate.setUTCMonth(0, 1 + ((4 - tempDate.getUTCDay() + 7) % 7));
    }
    return 1 + Math.ceil((firstThursday - tempDate.valueOf()) / 604800000);
  };

  let current = new Date(startDate.getTime());
  while (current <= endDate) {
    const y = current.getUTCFullYear();
    const m = current.getUTCMonth() + 1; // 1-12
    const d = current.getUTCDate();
    const dayOfWeek = current.getUTCDay(); // 0=Sun, 1=Mon, ..., 6=Sat
    const isoDayOfWeek = dayOfWeek === 0 ? 7 : dayOfWeek; // 1=Mon, ..., 7=Sun

    const dateId = `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const quarter = Math.ceil(m / 3);
    const semester = m <= 6 ? 1 : 2;

    dateRecords.push({
      dateId,
      fullDate: new Date(current.getTime()),
      year: y,
      semester,
      quarter,
      quarterLabel: `Q${quarter} ${y}`,
      month: m,
      monthName: frenchMonths[m - 1],
      weekOfYear: getISOWeek(current),
      dayOfMonth: d,
      dayOfWeek: isoDayOfWeek,
      dayName: frenchDays[dayOfWeek],
      isWeekend: isoDayOfWeek >= 6,
      isHoliday: false, // Default false
      fiscalYear: y,
      fiscalQuarter: quarter,
    });

    current.setUTCDate(current.getUTCDate() + 1);
  }

  // Batch insert in chunks of 500
  const chunkSize = 500;
  for (let i = 0; i < dateRecords.length; i += chunkSize) {
    const chunk = dateRecords.slice(i, i + chunkSize);
    // In Prisma, we can do createMany or upsert in loops.
    // Since this is a seed, createMany with skipDuplicates is easiest and fastest.
    await prisma.dimDate.createMany({
      data: chunk,
      skipDuplicates: true,
    });
  }
  console.log(`DimDate seeded with ${dateRecords.length} records.`);
  console.log('Seeding completed successfully.');
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
