-- =========================================================================
-- SEED DATA FOR USER ACCOUNTS
-- =========================================================================
-- Password for all demo accounts: 'admin_password_2026'
INSERT INTO USER_ACCOUNT (email, hashed_password, full_name, role) VALUES
('admin@moustachir.dz', crypt('admin_password_2026', gen_salt('bf', 12)), 'Admin Moustachir', 'admin'),
('manager@moustachir.dz', crypt('admin_password_2026', gen_salt('bf', 12)), 'Manager Moustachir', 'manager'),
('salesman@moustachir.dz', crypt('admin_password_2026', gen_salt('bf', 12)), 'Farid', 'salesman'),
('analyst@moustachir.dz', crypt('admin_password_2026', gen_salt('bf', 12)), 'Analyst Moustachir', 'analyst')
ON CONFLICT (email) DO NOTHING;

-- =========================================================================
-- SEED DATA FOR DIMENSIONS
-- =========================================================================

-- Seed DIM_SERVICE
INSERT INTO DIM_SERVICE (service_code, service_name_fr, service_category) VALUES
('consulting', 'Moustachir Consulting', 'Mixed'),
('COM', 'Moustachir COM', 'Mixed'),
('academy', 'Moustachir Academy', 'Mixed'),
('rentabilite', 'Moustachir Rentabilité', 'Mixed'),
('idarati', 'Idarati', 'Mixed')
ON CONFLICT (service_code) DO NOTHING;

-- Seed DIM_CHANNEL
INSERT INTO DIM_CHANNEL (channel_code, channel_name_fr, channel_type) VALUES
('marketing_campaign', 'Campagnes Marketing (FB/Google Ads)', 'paid'),
('event', 'Prospection Événementielle (Salon)', 'organic'),
('outbound', 'Prospection CRM Classique (Outbound)', 'outbound'),
('website', 'Inscriptions Site Web (Workshops)', 'organic')
ON CONFLICT (channel_code) DO NOTHING;

-- Seed DIM_SECTOR
INSERT INTO DIM_SECTOR (sector_code, sector_name_fr) VALUES
('professional_services', 'Services professionnels'),
('it_telecoms', 'IT & Télécoms'),
('industry_manufacture', 'Industrie & Manufacture'),
('construction_engineering', 'BTP & Ingénierie'),
('health', 'Santé'),
('logistics_transport', 'Logistique & Transport'),
('financial_services', 'Services financiers'),
('government_public', 'Administration publique')
ON CONFLICT (sector_code) DO NOTHING;

-- Seed DIM_PROJECT_STAGE
INSERT INTO DIM_PROJECT_STAGE (stage_code, stage_name_fr, priority_score) VALUES
('idea_only', 'Idée seule', 1),
('founding', 'En création', 2),
('existing', 'Entreprise existante', 3),
('seeking_funding', 'Recherche de financement', 4)
ON CONFLICT (stage_code) DO NOTHING;

-- Seed DIM_WORKSHOP
INSERT INTO DIM_WORKSHOP (workshop_code, workshop_name_fr, theme) VALUES
('workshop1', 'Communication & Émotions', 'Soft Skills'),
('workshop2', 'Comptabilité & Fiscalité', 'Finance'),
('workshop3', 'Leadership & Management', 'Management'),
('workshop4', 'Business Management', 'Business')
ON CONFLICT (workshop_code) DO NOTHING;

-- Seed DIM_SALESMAN with all normalized salesmen names
INSERT INTO DIM_SALESMAN (salesman_name) VALUES
('Farid'),
('Touri Maroua'),
('Hadjira'),
('Walid'),
('Dalel Moussaousaid'),
('Safir'),
('Hadjer Raissi'),
('Abdelbasset'),
('Lina'),
('Semmar Belkacem'),
('Younes Bahnas'),
('Rival'),
('Yacine'),
('Unassigned')
ON CONFLICT (salesman_name) DO NOTHING;

-- Seed SALESMAN_MAPPING with raw variants to normalized names
INSERT INTO SALESMAN_MAPPING (raw_name, normalized_name) VALUES
('farid', 'Farid'),
('Farid', 'Farid'),
('TOURI Maroua', 'Touri Maroua'),
('Touri maroua', 'Touri Maroua'),
('Touri', 'Touri Maroua'),
('Maroua', 'Touri Maroua'),
('Hadjira', 'Hadjira'),
('Walid', 'Walid'),
('Dalel moussaousaid', 'Dalel Moussaousaid'),
('dalal', 'Dalel Moussaousaid'),
('Dalel', 'Dalel Moussaousaid'),
('Safir', 'Safir'),
('raissi hadjer', 'Hadjer Raissi'),
('Hadjer raissi', 'Hadjer Raissi'),
('Abdelbasset', 'Abdelbasset'),
('Lina', 'Lina'),
('Semmar Belkacem', 'Semmar Belkacem'),
('Younes', 'Younes Bahnas'),
('BAHNAS YOUNES', 'Younes Bahnas'),
('Rival', 'Rival'),
('Yacine', 'Yacine')
ON CONFLICT (raw_name) DO NOTHING;

-- Populate DIM_DATE dynamically from 2024 to 2028
INSERT INTO DIM_DATE (date_id, year, quarter, month, week, day_of_week, day_name_fr, month_name_fr, is_weekend)
SELECT
    d::date as date_id,
    EXTRACT(YEAR FROM d)::integer as year,
    EXTRACT(QUARTER FROM d)::integer as quarter,
    EXTRACT(MONTH FROM d)::integer as month,
    EXTRACT(WEEK FROM d)::integer as week,
    EXTRACT(ISODOW FROM d)::integer as day_of_week,
    CASE EXTRACT(ISODOW FROM d)::integer
        WHEN 1 THEN 'Lundi'
        WHEN 2 THEN 'Mardi'
        WHEN 3 THEN 'Mercredi'
        WHEN 4 THEN 'Jeudi'
        WHEN 5 THEN 'Vendredi'
        WHEN 6 THEN 'Samedi'
        WHEN 7 THEN 'Dimanche'
    END as day_name_fr,
    CASE EXTRACT(MONTH FROM d)::integer
        WHEN 1 THEN 'Janvier'
        WHEN 2 THEN 'Février'
        WHEN 3 THEN 'Mars'
        WHEN 4 THEN 'Avril'
        WHEN 5 THEN 'Mai'
        WHEN 6 THEN 'Juin'
        WHEN 7 THEN 'Juillet'
        WHEN 8 THEN 'Août'
        WHEN 9 THEN 'Septembre'
        WHEN 10 THEN 'Octobre'
        WHEN 11 THEN 'Novembre'
        WHEN 12 THEN 'Décembre'
    END as month_name_fr,
    CASE WHEN EXTRACT(ISODOW FROM d) IN (6, 7) THEN TRUE ELSE FALSE END as is_weekend
FROM generate_series('2024-01-01'::timestamp, '2028-12-31'::timestamp, '1 day'::interval) d
ON CONFLICT (date_id) DO NOTHING;
