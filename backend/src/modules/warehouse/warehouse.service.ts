import { prisma } from '../../shared/prisma';

export interface CustomerQuery {
  page: number;
  limit: number;
  source?: string;
  service?: string;
  stage?: string;
  search?: string;
}

export interface LeadQuery {
  page: number;
  limit: number;
  source?: string;
  service?: string;
  salesmanId?: string;
}

export class WarehouseService {
  static async getCustomers(query: CustomerQuery) {
    const { page, limit, source, service, stage, search } = query;
    const skip = (page - 1) * limit;

    const where: any = {};

    if (source) {
      where.firstSource = source;
    }

    if (service) {
      where.leads = {
        some: {
          service: { code: service },
        },
      };
    }

    if (stage) {
      where.eventParticipations = {
        some: {
          projectStage: stage,
        },
      };
    }

    if (search) {
      where.OR = [
        { fullName: { contains: search, mode: 'insensitive' } },
        { email: { contains: search, mode: 'insensitive' } },
        { phoneRaw: { contains: search, mode: 'insensitive' } },
        { phoneNormalized: { contains: search, mode: 'insensitive' } },
      ];
    }

    const [data, total] = await Promise.all([
      prisma.dimCustomer.findMany({
        where,
        orderBy: { createdAt: 'desc' },
        skip,
        take: limit,
      }),
      prisma.dimCustomer.count({ where }),
    ]);

    return {
      data,
      meta: {
        total,
        page,
        limit,
        pages: Math.ceil(total / limit),
      },
    };
  }

  static async getCustomerById(id: string) {
    const customer = await prisma.dimCustomer.findUnique({
      where: { id },
    });

    if (!customer) {
      throw { status: 404, message: 'Prospect introuvable' };
    }

    return customer;
  }

  static async getCustomerTimeline(id: string) {
    const customer = await prisma.dimCustomer.findUnique({
      where: { id },
      include: {
        leads: {
          include: {
            sourceSystem: true,
            service: true,
            employee: true,
          },
        },
        opportunities: {
          include: {
            service: true,
            employee: true,
          },
        },
        invoices: {
          include: {
            service: true,
            employee: true,
          },
        },
        eventParticipations: {
          include: {
            event: true,
          },
        },
      },
    });

    if (!customer) {
      throw { status: 404, message: 'Prospect introuvable' };
    }

    // Combine into a single sorted timeline array
    const timeline: Array<{
      id: string;
      type: 'lead' | 'opportunity' | 'invoice' | 'event';
      date: Date;
      title: string;
      description: string;
      meta?: any;
    }> = [];

    // 1. Leads
    for (const lead of customer.leads) {
      timeline.push({
        id: lead.id,
        type: 'lead',
        date: lead.leadDate,
        title: 'Acquisition de Lead',
        description: `Lead qualifié via canal ${lead.sourceSystem.name} pour le service ${lead.service?.name || 'Inconnu'}.`,
        meta: {
          source: lead.sourceSystem.name,
          service: lead.service?.name,
          salesman: lead.employee?.canonicalName,
          stage: lead.projectStage,
        },
      });
    }

    // 2. Opportunities
    for (const opt of customer.opportunities) {
      timeline.push({
        id: opt.id,
        type: 'opportunity',
        date: opt.createdAt,
        title: 'Opportunité Commerciale',
        description: `Transition de statut de '${opt.fromStatus}' à '${opt.toStatus}'. ${
          opt.isWon ? 'Gagnée 🎉' : opt.isLost ? `Perdue ❌ (${opt.lossReason})` : 'En cours'
        }`,
        meta: {
          dealValue: opt.dealValueDzd ? Number(opt.dealValueDzd) : 0,
          salesman: opt.employee?.canonicalName,
          service: opt.service?.name,
        },
      });
    }

    // 3. Invoices
    for (const inv of customer.invoices) {
      timeline.push({
        id: inv.id,
        type: 'invoice',
        date: inv.createdAt,
        title: `Facture émise - N° ${inv.invoiceNumber}`,
        description: `Facture de ${inv.amountDzd} DZD. Statut de paiement: ${inv.paymentStatus}.`,
        meta: {
          amount: Number(inv.amountDzd),
          status: inv.paymentStatus,
          dueDate: inv.dueDate,
          paidAt: inv.paidAt,
        },
      });
    }

    // 4. Events
    for (const part of customer.eventParticipations) {
      timeline.push({
        id: part.id,
        type: 'event',
        date: part.createdAt,
        title: `Participation Événement - ${part.event.name}`,
        description: `Présence enregistrée. Stade projet déclaré: ${part.projectStage || 'Inconnu'}.`,
        meta: {
          eventName: part.event.name,
          eventDate: part.event.startDate,
          checkedIn: part.checkedIn,
        },
      });
    }

    // Sort descending by date
    timeline.sort((a, b) => b.date.getTime() - a.date.getTime());

    return timeline;
  }

  static async getLeads(query: LeadQuery) {
    const { page, limit, source, service, salesmanId } = query;
    const skip = (page - 1) * limit;

    const where: any = {};
    if (source) {
      where.sourceSystem = { code: source };
    }
    if (service) {
      where.service = { code: service };
    }
    if (salesmanId) {
      where.employeeId = salesmanId;
    }

    const [data, total] = await Promise.all([
      prisma.factLead.findMany({
        where,
        orderBy: { leadDate: 'desc' },
        skip,
        take: limit,
        include: {
          customer: true,
          sourceSystem: true,
          service: true,
          employee: true,
        },
      }),
      prisma.factLead.count({ where }),
    ]);

    return {
      data,
      meta: {
        total,
        page,
        limit,
        pages: Math.ceil(total / limit),
      },
    };
  }
}
