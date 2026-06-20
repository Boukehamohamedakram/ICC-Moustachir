-- DropForeignKey
ALTER TABLE "dim_employee" DROP CONSTRAINT "dim_employee_departmentId_fkey";

-- DropForeignKey
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_customerId_fkey";

-- DropForeignKey
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_sourceSystemId_fkey";

-- DropForeignKey
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_serviceId_fkey";

-- DropForeignKey
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_employeeId_fkey";

-- DropForeignKey
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_campaignId_fkey";

-- DropForeignKey
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_batchId_fkey";

-- DropForeignKey
ALTER TABLE "fact_opportunity" DROP CONSTRAINT "fact_opportunity_customerId_fkey";

-- DropForeignKey
ALTER TABLE "fact_opportunity" DROP CONSTRAINT "fact_opportunity_employeeId_fkey";

-- DropForeignKey
ALTER TABLE "fact_opportunity" DROP CONSTRAINT "fact_opportunity_serviceId_fkey";

-- DropForeignKey
ALTER TABLE "fact_opportunity" DROP CONSTRAINT "fact_opportunity_batchId_fkey";

-- DropForeignKey
ALTER TABLE "fact_invoice" DROP CONSTRAINT "fact_invoice_customerId_fkey";

-- DropForeignKey
ALTER TABLE "fact_invoice" DROP CONSTRAINT "fact_invoice_serviceId_fkey";

-- DropForeignKey
ALTER TABLE "fact_invoice" DROP CONSTRAINT "fact_invoice_employeeId_fkey";

-- DropForeignKey
ALTER TABLE "fact_invoice" DROP CONSTRAINT "fact_invoice_batchId_fkey";

-- DropForeignKey
ALTER TABLE "fact_payment" DROP CONSTRAINT "fact_payment_invoiceId_fkey";

-- DropForeignKey
ALTER TABLE "fact_payment" DROP CONSTRAINT "fact_payment_batchId_fkey";

-- DropForeignKey
ALTER TABLE "fact_event_participation" DROP CONSTRAINT "fact_event_participation_customerId_fkey";

-- DropForeignKey
ALTER TABLE "fact_event_participation" DROP CONSTRAINT "fact_event_participation_eventId_fkey";

-- DropForeignKey
ALTER TABLE "fact_event_participation" DROP CONSTRAINT "fact_event_participation_batchId_fkey";

-- DropForeignKey
ALTER TABLE "fact_campaign_performance" DROP CONSTRAINT "fact_campaign_performance_campaignId_fkey";

-- DropForeignKey
ALTER TABLE "fact_campaign_performance" DROP CONSTRAINT "fact_campaign_performance_batchId_fkey";

-- DropForeignKey
ALTER TABLE "fact_project_activity" DROP CONSTRAINT "fact_project_activity_projectId_fkey";

-- DropForeignKey
ALTER TABLE "fact_project_activity" DROP CONSTRAINT "fact_project_activity_employeeId_fkey";

-- DropForeignKey
ALTER TABLE "fact_project_activity" DROP CONSTRAINT "fact_project_activity_batchId_fkey";

-- DropForeignKey
ALTER TABLE "ingestion_batch" DROP CONSTRAINT "ingestion_batch_sourceSystemId_fkey";

-- DropIndex
DROP INDEX "dim_service_code_key";

-- AlterTable
ALTER TABLE "dim_date" DROP CONSTRAINT "dim_date_pkey",
DROP COLUMN "dateId",
DROP COLUMN "dayName",
DROP COLUMN "dayOfMonth",
DROP COLUMN "dayOfWeek",
DROP COLUMN "fiscalQuarter",
DROP COLUMN "fiscalYear",
DROP COLUMN "fullDate",
DROP COLUMN "isHoliday",
DROP COLUMN "isWeekend",
DROP COLUMN "monthName",
DROP COLUMN "quarterLabel",
DROP COLUMN "semester",
DROP COLUMN "weekOfYear",
ADD COLUMN     "date_id" DATE NOT NULL,
ADD COLUMN     "day_name_fr" VARCHAR(20) NOT NULL,
ADD COLUMN     "day_of_week" INTEGER NOT NULL,
ADD COLUMN     "is_weekend" BOOLEAN NOT NULL,
ADD COLUMN     "month_name_fr" VARCHAR(20) NOT NULL,
ADD COLUMN     "week" INTEGER NOT NULL,
ADD CONSTRAINT "dim_date_pkey" PRIMARY KEY ("date_id");

-- AlterTable
ALTER TABLE "dim_service" DROP CONSTRAINT "dim_service_pkey",
DROP COLUMN "avgDealValueDzd",
DROP COLUMN "category",
DROP COLUMN "code",
DROP COLUMN "id",
DROP COLUMN "isActive",
DROP COLUMN "name",
DROP COLUMN "sortOrder",
DROP COLUMN "targetAudience",
ADD COLUMN     "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
ADD COLUMN     "deleted_at" TIMESTAMPTZ(6),
ADD COLUMN     "is_active" BOOLEAN DEFAULT true,
ADD COLUMN     "service_category" VARCHAR(50) NOT NULL DEFAULT 'Mixed',
ADD COLUMN     "service_code" VARCHAR(50) NOT NULL,
ADD COLUMN     "service_id" SERIAL NOT NULL,
ADD COLUMN     "service_name_fr" VARCHAR(100) NOT NULL,
ADD CONSTRAINT "dim_service_pkey" PRIMARY KEY ("service_id");

-- AlterTable
ALTER TABLE "fact_lead" DROP CONSTRAINT "fact_lead_pkey",
DROP COLUMN "batchId",
DROP COLUMN "campaignId",
DROP COLUMN "companyName",
DROP COLUMN "createdAt",
DROP COLUMN "customerId",
DROP COLUMN "dateId",
DROP COLUMN "emailValid",
DROP COLUMN "employeeId",
DROP COLUMN "hasSalesman",
DROP COLUMN "id",
DROP COLUMN "isCrossSourceDup",
DROP COLUMN "isInternalDup",
DROP COLUMN "leadCount",
DROP COLUMN "leadDate",
DROP COLUMN "phoneValid",
DROP COLUMN "projectName",
DROP COLUMN "projectStage",
DROP COLUMN "sectorCode",
DROP COLUMN "serviceId",
DROP COLUMN "sourceSystemId",
DROP COLUMN "workshopCode",
ADD COLUMN     "channel_id" INTEGER,
ADD COLUMN     "company_name" VARCHAR(255),
ADD COLUMN     "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
ADD COLUMN     "date_id" DATE,
ADD COLUMN     "deleted_at" TIMESTAMPTZ(6),
ADD COLUMN     "email_valid" BOOLEAN DEFAULT true,
ADD COLUMN     "ingestion_batch_id" UUID,
ADD COLUMN     "is_cross_source_dup" BOOLEAN DEFAULT false,
ADD COLUMN     "lead_date" TIMESTAMPTZ(6) NOT NULL,
ADD COLUMN     "lead_id" UUID NOT NULL DEFAULT gen_random_uuid(),
ADD COLUMN     "project_name" TEXT,
ADD COLUMN     "prospect_id" UUID,
ADD COLUMN     "salesman_id" INTEGER,
ADD COLUMN     "sector_id" INTEGER,
ADD COLUMN     "service_id" INTEGER,
ADD COLUMN     "stage_id" INTEGER,
ADD COLUMN     "workshop_id" INTEGER,
ADD CONSTRAINT "fact_lead_pkey" PRIMARY KEY ("lead_id", "lead_date");

-- AlterTable
ALTER TABLE "fact_opportunity" DROP CONSTRAINT "fact_opportunity_pkey",
DROP COLUMN "batchId",
DROP COLUMN "createdAt",
DROP COLUMN "customerId",
DROP COLUMN "dateId",
DROP COLUMN "daysInStage",
DROP COLUMN "dealValueDzd",
DROP COLUMN "employeeId",
DROP COLUMN "fromStatus",
DROP COLUMN "id",
DROP COLUMN "isLost",
DROP COLUMN "isPlaceholder",
DROP COLUMN "isWon",
DROP COLUMN "lossReason",
DROP COLUMN "serviceId",
DROP COLUMN "toStatus",
DROP COLUMN "totalCycleDays",
ADD COLUMN     "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
ADD COLUMN     "deal_value_dzd" DECIMAL(15,2),
ADD COLUMN     "employee_id" INTEGER,
ADD COLUMN     "from_status" VARCHAR(50),
ADD COLUMN     "is_placeholder" BOOLEAN DEFAULT true,
ADD COLUMN     "is_won" BOOLEAN DEFAULT false,
ADD COLUMN     "opportunity_id" UUID NOT NULL DEFAULT gen_random_uuid(),
ADD COLUMN     "prospect_id" UUID,
ADD COLUMN     "service_id" INTEGER,
ADD COLUMN     "to_status" VARCHAR(50),
ADD COLUMN     "total_cycle_days" INTEGER,
ADD CONSTRAINT "fact_opportunity_pkey" PRIMARY KEY ("opportunity_id");

-- AlterTable
ALTER TABLE "fact_project_activity" DROP CONSTRAINT "fact_project_activity_pkey",
DROP COLUMN "activityType",
DROP COLUMN "actualEndDate",
DROP COLUMN "batchId",
DROP COLUMN "completionPct",
DROP COLUMN "createdAt",
DROP COLUMN "dateId",
DROP COLUMN "delayDays",
DROP COLUMN "employeeId",
DROP COLUMN "id",
DROP COLUMN "isDelivered",
DROP COLUMN "isOnTime",
DROP COLUMN "isPlaceholder",
DROP COLUMN "plannedEndDate",
DROP COLUMN "projectId",
DROP COLUMN "satisfactionScore",
ADD COLUMN     "activity_id" UUID NOT NULL DEFAULT gen_random_uuid(),
ADD COLUMN     "activity_type" VARCHAR(50),
ADD COLUMN     "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
ADD COLUMN     "date_id" DATE,
ADD COLUMN     "delay_days" INTEGER,
ADD COLUMN     "employee_id" INTEGER,
ADD COLUMN     "is_delivered" BOOLEAN DEFAULT false,
ADD COLUMN     "is_on_time" BOOLEAN DEFAULT true,
ADD COLUMN     "is_placeholder" BOOLEAN DEFAULT true,
ADD COLUMN     "project_id" UUID,
ADD COLUMN     "satisfaction_score" DECIMAL(3,2),
ADD CONSTRAINT "fact_project_activity_pkey" PRIMARY KEY ("activity_id");

-- DropTable
DROP TABLE "dim_customer";

-- DropTable
DROP TABLE "dim_department";

-- DropTable
DROP TABLE "dim_employee";

-- DropTable
DROP TABLE "dim_project";

-- DropTable
DROP TABLE "dim_event";

-- DropTable
DROP TABLE "dim_campaign";

-- DropTable
DROP TABLE "dim_source_system";

-- DropTable
DROP TABLE "fact_invoice";

-- DropTable
DROP TABLE "fact_payment";

-- DropTable
DROP TABLE "fact_event_participation";

-- DropTable
DROP TABLE "fact_campaign_performance";

-- DropTable
DROP TABLE "ingestion_batch";

-- DropTable
DROP TABLE "users";

-- DropTable
DROP TABLE "audit_log";

-- CreateTable
CREATE TABLE "dim_channel" (
    "channel_id" SERIAL NOT NULL,
    "channel_code" VARCHAR(50) NOT NULL,
    "channel_name_fr" VARCHAR(100) NOT NULL,
    "channel_type" VARCHAR(50) NOT NULL,
    "is_active" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "dim_channel_pkey" PRIMARY KEY ("channel_id")
);

-- CreateTable
CREATE TABLE "dim_project_stage" (
    "stage_id" SERIAL NOT NULL,
    "stage_code" VARCHAR(50) NOT NULL,
    "stage_name_fr" VARCHAR(100) NOT NULL,
    "priority_score" INTEGER NOT NULL DEFAULT 1,
    "is_active" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "dim_project_stage_pkey" PRIMARY KEY ("stage_id")
);

-- CreateTable
CREATE TABLE "dim_prospect" (
    "prospect_id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "email" VARCHAR(255) NOT NULL,
    "email_valid" BOOLEAN DEFAULT true,
    "full_name" VARCHAR(255),
    "phone_normalized" VARCHAR(20),
    "phone_raw" VARCHAR(50),
    "first_seen_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "first_source" VARCHAR(50),
    "multi_channel" BOOLEAN DEFAULT false,
    "is_duplicate" BOOLEAN DEFAULT false,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "dim_prospect_pkey" PRIMARY KEY ("prospect_id")
);

-- CreateTable
CREATE TABLE "dim_salesman" (
    "salesman_id" SERIAL NOT NULL,
    "salesman_name" VARCHAR(100) NOT NULL,
    "is_active" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "dim_salesman_pkey" PRIMARY KEY ("salesman_id")
);

-- CreateTable
CREATE TABLE "dim_sector" (
    "sector_id" SERIAL NOT NULL,
    "sector_code" VARCHAR(100) NOT NULL,
    "sector_name_fr" VARCHAR(100) NOT NULL,
    "is_active" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "dim_sector_pkey" PRIMARY KEY ("sector_id")
);

-- CreateTable
CREATE TABLE "dim_workshop" (
    "workshop_id" SERIAL NOT NULL,
    "workshop_code" VARCHAR(50) NOT NULL,
    "workshop_name_fr" VARCHAR(200) NOT NULL,
    "theme" VARCHAR(100),
    "is_active" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "dim_workshop_pkey" PRIMARY KEY ("workshop_id")
);

-- CreateTable
CREATE TABLE "fact_financial" (
    "transaction_id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "service_id" INTEGER,
    "salesman_id" INTEGER,
    "transaction_date" DATE NOT NULL,
    "revenue_dzd" DECIMAL(15,2) NOT NULL,
    "cost_dzd" DECIMAL(15,2) NOT NULL,
    "margin_dzd" DECIMAL(15,2) DEFAULT (revenue_dzd - cost_dzd),
    "transaction_type" VARCHAR(50) NOT NULL,
    "is_placeholder" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "fact_financial_pkey" PRIMARY KEY ("transaction_id")
);

-- CreateTable
CREATE TABLE "fact_pipeline" (
    "pipeline_id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "prospect_id" UUID,
    "salesman_id" INTEGER,
    "service_id" INTEGER,
    "lead_date" DATE NOT NULL,
    "status" VARCHAR(50) NOT NULL,
    "conversion_date" DATE,
    "deal_value_dzd" DECIMAL(15,2),
    "cycle_days" INTEGER DEFAULT (conversion_date - lead_date),
    "is_placeholder" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "fact_pipeline_pkey" PRIMARY KEY ("pipeline_id")
);

-- CreateTable
CREATE TABLE "ingestion_log" (
    "batch_id" UUID NOT NULL DEFAULT gen_random_uuid(),
    "filename" VARCHAR(255) NOT NULL,
    "source_type" VARCHAR(50) NOT NULL,
    "uploaded_by" VARCHAR(100),
    "ingested_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "row_count_raw" INTEGER NOT NULL DEFAULT 0,
    "row_count_cleaned" INTEGER NOT NULL DEFAULT 0,
    "row_count_rejected" INTEGER NOT NULL DEFAULT 0,
    "status" VARCHAR(20) NOT NULL,
    "error_details" JSONB DEFAULT '[]',

    CONSTRAINT "ingestion_log_pkey" PRIMARY KEY ("batch_id")
);

-- CreateTable
CREATE TABLE "salesman_mapping" (
    "mapping_id" SERIAL NOT NULL,
    "raw_name" VARCHAR(100) NOT NULL,
    "normalized_name" VARCHAR(100) NOT NULL,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "salesman_mapping_pkey" PRIMARY KEY ("mapping_id")
);

-- CreateTable
CREATE TABLE "user_account" (
    "user_id" SERIAL NOT NULL,
    "email" VARCHAR(255) NOT NULL,
    "hashed_password" VARCHAR(255) NOT NULL,
    "full_name" VARCHAR(100),
    "role" VARCHAR(50) NOT NULL,
    "is_active" BOOLEAN DEFAULT true,
    "created_at" TIMESTAMPTZ(6) DEFAULT CURRENT_TIMESTAMP,
    "deleted_at" TIMESTAMPTZ(6),

    CONSTRAINT "user_account_pkey" PRIMARY KEY ("user_id")
);

-- CreateIndex
CREATE UNIQUE INDEX "dim_channel_channel_code_key" ON "dim_channel"("channel_code" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "dim_project_stage_stage_code_key" ON "dim_project_stage"("stage_code" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "dim_prospect_email_key" ON "dim_prospect"("email" ASC);

-- CreateIndex
CREATE INDEX "idx_dim_prospect_email" ON "dim_prospect"("email" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "dim_salesman_salesman_name_key" ON "dim_salesman"("salesman_name" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "dim_sector_sector_code_key" ON "dim_sector"("sector_code" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "dim_workshop_workshop_code_key" ON "dim_workshop"("workshop_code" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "salesman_mapping_raw_name_key" ON "salesman_mapping"("raw_name" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "user_account_email_key" ON "user_account"("email" ASC);

-- CreateIndex
CREATE UNIQUE INDEX "dim_service_service_code_key" ON "dim_service"("service_code" ASC);

-- CreateIndex
CREATE INDEX "idx_fact_lead_channel" ON "fact_lead"("channel_id" ASC);

-- CreateIndex
CREATE INDEX "idx_fact_lead_date" ON "fact_lead"("date_id" ASC);

-- CreateIndex
CREATE INDEX "idx_fact_lead_prospect" ON "fact_lead"("prospect_id" ASC);

-- CreateIndex
CREATE INDEX "idx_fact_lead_salesman" ON "fact_lead"("salesman_id" ASC);

-- CreateIndex
CREATE INDEX "idx_fact_lead_service" ON "fact_lead"("service_id" ASC);

-- AddForeignKey
ALTER TABLE "fact_financial" ADD CONSTRAINT "fact_financial_salesman_id_fkey" FOREIGN KEY ("salesman_id") REFERENCES "dim_salesman"("salesman_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_financial" ADD CONSTRAINT "fact_financial_service_id_fkey" FOREIGN KEY ("service_id") REFERENCES "dim_service"("service_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_financial" ADD CONSTRAINT "fact_financial_transaction_date_fkey" FOREIGN KEY ("transaction_date") REFERENCES "dim_date"("date_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_channel_id_fkey" FOREIGN KEY ("channel_id") REFERENCES "dim_channel"("channel_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_date_id_fkey" FOREIGN KEY ("date_id") REFERENCES "dim_date"("date_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_ingestion_batch_id_fkey" FOREIGN KEY ("ingestion_batch_id") REFERENCES "ingestion_log"("batch_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_prospect_id_fkey" FOREIGN KEY ("prospect_id") REFERENCES "dim_prospect"("prospect_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_salesman_id_fkey" FOREIGN KEY ("salesman_id") REFERENCES "dim_salesman"("salesman_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_sector_id_fkey" FOREIGN KEY ("sector_id") REFERENCES "dim_sector"("sector_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_service_id_fkey" FOREIGN KEY ("service_id") REFERENCES "dim_service"("service_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_stage_id_fkey" FOREIGN KEY ("stage_id") REFERENCES "dim_project_stage"("stage_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_lead" ADD CONSTRAINT "fact_lead_workshop_id_fkey" FOREIGN KEY ("workshop_id") REFERENCES "dim_workshop"("workshop_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_pipeline" ADD CONSTRAINT "fact_pipeline_conversion_date_fkey" FOREIGN KEY ("conversion_date") REFERENCES "dim_date"("date_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_pipeline" ADD CONSTRAINT "fact_pipeline_lead_date_fkey" FOREIGN KEY ("lead_date") REFERENCES "dim_date"("date_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_pipeline" ADD CONSTRAINT "fact_pipeline_prospect_id_fkey" FOREIGN KEY ("prospect_id") REFERENCES "dim_prospect"("prospect_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_pipeline" ADD CONSTRAINT "fact_pipeline_salesman_id_fkey" FOREIGN KEY ("salesman_id") REFERENCES "dim_salesman"("salesman_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

-- AddForeignKey
ALTER TABLE "fact_pipeline" ADD CONSTRAINT "fact_pipeline_service_id_fkey" FOREIGN KEY ("service_id") REFERENCES "dim_service"("service_id") ON DELETE NO ACTION ON UPDATE NO ACTION;

