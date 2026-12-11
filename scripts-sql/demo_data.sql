CREATE DATABASE coal_demo;

\c coal_demo

CREATE TABLE truck_models_facts_and_plans (
    id SERIAL PRIMARY KEY,
    dt DATE NOT NULL,
    filial_name TEXT NOT NULL,
    fcoal_name TEXT NOT NULL,
    shift_n INT NOT NULL,
    model_name TEXT NOT NULL,
    cargo_turnover_by_model NUMERIC(16,2),
    weight_passport_by_model NUMERIC(16,2),
    cargo_turnover_shift_plan_by_model NUMERIC(16,2),
    weight_shift_plan_by_model NUMERIC(16,2)
);

WITH dates(n) AS (SELECT generate_series(1, 3)),
     models(model_name, n) AS (
         VALUES ('BelAZ 7513', 1), ('CAT 785C', 2), ('Komatsu 830E', 3)
     ),
     shifts(n) AS (SELECT generate_series(1, 2))
INSERT INTO truck_models_facts_and_plans (
    dt, filial_name, fcoal_name, shift_n, model_name,
    cargo_turnover_by_model, weight_passport_by_model,
    cargo_turnover_shift_plan_by_model, weight_shift_plan_by_model
)
SELECT
    DATE '2026-12-01' + (dates.n - 1),
    CASE WHEN models.n = 3 THEN 'Разрез Восточный' ELSE 'Разрез Северный' END,
    'Поле №' || (1 + (models.n + shifts.n) % 2),
    shifts.n,
    models.model_name,
    (1000 + 150 * models.n) * (20 + 3 * models.n + 2 * shifts.n) * (1 + 0.03 * dates.n),
    (1000 + 150 * models.n) * (1 + 0.03 * dates.n),
    (1000 + 150 * models.n) * (22 + 3 * models.n + 2 * shifts.n),
    (1000 + 150 * models.n)
FROM dates CROSS JOIN models CROSS JOIN shifts;

CREATE TABLE truck_models (
    model_name TEXT PRIMARY KEY,
    capacity_t NUMERIC(6,1) NOT NULL
);
INSERT INTO truck_models VALUES
    ('BelAZ 7513', 130.0),
    ('CAT 785C', 136.0),
    ('Komatsu 830E', 231.0);

CREATE TABLE filials (
    filial_name TEXT PRIMARY KEY,
    region TEXT NOT NULL
);
INSERT INTO filials VALUES
    ('Разрез Северный', 'Кузбасс'),
    ('Разрез Восточный', 'Кузбасс');

SELECT model_name,
       ROUND(SUM(cargo_turnover_by_model) / SUM(weight_passport_by_model), 2) AS avg_shoulder_fact_km,
       ROUND(SUM(cargo_turnover_shift_plan_by_model) / SUM(weight_shift_plan_by_model), 2) AS avg_shoulder_plan_km
FROM truck_models_facts_and_plans
GROUP BY model_name
ORDER BY model_name;
