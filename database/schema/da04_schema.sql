--
-- PostgreSQL database dump
--

\restrict hzHGUnMPjA3bHLLmLUqbA5R5fbYcq74RVyTPERr8b1tKChyj6UF8wnwNh2KY3DK

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: finance; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA finance;


--
-- Name: reporting; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA reporting;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: accounts; Type: TABLE; Schema: finance; Owner: -
--

CREATE TABLE finance.accounts (
    account_code integer NOT NULL,
    account_name character varying(100) NOT NULL,
    account_type character varying(30) NOT NULL,
    normal_balance character varying(10) NOT NULL,
    CONSTRAINT accounts_normal_balance_check CHECK (((normal_balance)::text = ANY ((ARRAY['Debit'::character varying, 'Credit'::character varying])::text[])))
);


--
-- Name: budgets; Type: TABLE; Schema: finance; Owner: -
--

CREATE TABLE finance.budgets (
    budget_id character varying(20) NOT NULL,
    budget_month date NOT NULL,
    department_id integer NOT NULL,
    budget_amount numeric(15,2) NOT NULL,
    currency character varying(3) DEFAULT 'INR'::character varying NOT NULL,
    CONSTRAINT budgets_budget_amount_check CHECK ((budget_amount >= (0)::numeric))
);


--
-- Name: departments; Type: TABLE; Schema: finance; Owner: -
--

CREATE TABLE finance.departments (
    department_id integer NOT NULL,
    department_name character varying(100) NOT NULL
);


--
-- Name: journal_entries; Type: TABLE; Schema: finance; Owner: -
--

CREATE TABLE finance.journal_entries (
    line_id bigint NOT NULL,
    journal_id character varying(20) NOT NULL,
    entry_date date NOT NULL,
    department_id integer NOT NULL,
    description character varying(250) NOT NULL,
    account_code integer NOT NULL,
    debit numeric(15,2) DEFAULT 0 NOT NULL,
    credit numeric(15,2) DEFAULT 0 NOT NULL,
    CONSTRAINT journal_entries_check CHECK ((((debit > (0)::numeric) AND (credit = (0)::numeric)) OR ((credit > (0)::numeric) AND (debit = (0)::numeric)))),
    CONSTRAINT journal_entries_credit_check CHECK ((credit >= (0)::numeric)),
    CONSTRAINT journal_entries_debit_check CHECK ((debit >= (0)::numeric))
);


--
-- Name: journal_entries_line_id_seq; Type: SEQUENCE; Schema: finance; Owner: -
--

ALTER TABLE finance.journal_entries ALTER COLUMN line_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME finance.journal_entries_line_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: vw_profit_loss; Type: VIEW; Schema: reporting; Owner: -
--

CREATE VIEW reporting.vw_profit_loss AS
 WITH account_totals AS (
         SELECT a.account_type,
            a.account_code,
            a.account_name,
            COALESCE(sum(j.credit), (0)::numeric) AS total_credit,
            COALESCE(sum(j.debit), (0)::numeric) AS total_debit
           FROM (finance.accounts a
             LEFT JOIN finance.journal_entries j ON (((a.account_code = j.account_code) AND (j.entry_date >= '2025-04-01'::date) AND (j.entry_date < '2026-04-01'::date))))
          WHERE ((a.account_type)::text = ANY ((ARRAY['Revenue'::character varying, 'Expense'::character varying])::text[]))
          GROUP BY a.account_type, a.account_code, a.account_name
        )
 SELECT account_type,
    account_code,
    account_name,
        CASE
            WHEN ((account_type)::text = 'Revenue'::text) THEN (total_credit - total_debit)
            ELSE (total_debit - total_credit)
        END AS amount
   FROM account_totals;


--
-- Name: vw_profit_loss_summary; Type: VIEW; Schema: reporting; Owner: -
--

CREATE VIEW reporting.vw_profit_loss_summary AS
 SELECT COALESCE(sum(
        CASE
            WHEN ((account_type)::text = 'Revenue'::text) THEN amount
            ELSE (0)::numeric
        END), (0)::numeric) AS total_revenue,
    COALESCE(sum(
        CASE
            WHEN ((account_type)::text = 'Expense'::text) THEN amount
            ELSE (0)::numeric
        END), (0)::numeric) AS total_expenses,
    COALESCE(sum(
        CASE
            WHEN ((account_type)::text = 'Revenue'::text) THEN amount
            ELSE (- amount)
        END), (0)::numeric) AS net_profit_loss,
        CASE
            WHEN (sum(
            CASE
                WHEN ((account_type)::text = 'Revenue'::text) THEN amount
                ELSE (0)::numeric
            END) > (0)::numeric) THEN round(((100.0 * sum(
            CASE
                WHEN ((account_type)::text = 'Revenue'::text) THEN amount
                ELSE (- amount)
            END)) / sum(
            CASE
                WHEN ((account_type)::text = 'Revenue'::text) THEN amount
                ELSE (0)::numeric
            END)), 2)
            ELSE (0)::numeric
        END AS net_profit_margin_pct
   FROM reporting.vw_profit_loss;


--
-- Name: vw_trial_balance; Type: VIEW; Schema: reporting; Owner: -
--

CREATE VIEW reporting.vw_trial_balance AS
 SELECT a.account_code,
    a.account_name,
    a.account_type,
    COALESCE(sum(j.debit), (0)::numeric) AS total_debit,
    COALESCE(sum(j.credit), (0)::numeric) AS total_credit,
        CASE
            WHEN ((a.normal_balance)::text = 'Debit'::text) THEN (COALESCE(sum(j.debit), (0)::numeric) - COALESCE(sum(j.credit), (0)::numeric))
            ELSE (COALESCE(sum(j.credit), (0)::numeric) - COALESCE(sum(j.debit), (0)::numeric))
        END AS closing_balance
   FROM (finance.accounts a
     LEFT JOIN finance.journal_entries j ON ((a.account_code = j.account_code)))
  GROUP BY a.account_code, a.account_name, a.account_type, a.normal_balance;


--
-- Name: vw_balance_sheet; Type: VIEW; Schema: reporting; Owner: -
--

CREATE VIEW reporting.vw_balance_sheet AS
 WITH balances AS (
         SELECT vw_trial_balance.account_code,
            vw_trial_balance.account_name,
            vw_trial_balance.account_type,
            vw_trial_balance.closing_balance
           FROM reporting.vw_trial_balance
        ), profit AS (
         SELECT vw_profit_loss_summary.net_profit_loss
           FROM reporting.vw_profit_loss_summary
        )
 SELECT b.account_code,
    b.account_name,
    b.account_type,
        CASE
            WHEN ((b.account_name)::text = 'Retained Earnings'::text) THEN p.net_profit_loss
            WHEN ((b.account_type)::text = 'Asset'::text) THEN b.closing_balance
            WHEN ((b.account_type)::text = 'Contra Asset'::text) THEN (- b.closing_balance)
            WHEN ((b.account_type)::text = ANY ((ARRAY['Liability'::character varying, 'Equity'::character varying])::text[])) THEN b.closing_balance
            ELSE (0)::numeric
        END AS balance_amount
   FROM (balances b
     CROSS JOIN profit p)
  WHERE ((b.account_type)::text = ANY ((ARRAY['Asset'::character varying, 'Contra Asset'::character varying, 'Liability'::character varying, 'Equity'::character varying])::text[]));


--
-- Name: vw_budget_vs_actual; Type: VIEW; Schema: reporting; Owner: -
--

CREATE VIEW reporting.vw_budget_vs_actual AS
 WITH actuals AS (
         SELECT j.department_id,
            (date_trunc('month'::text, (j.entry_date)::timestamp with time zone))::date AS budget_month,
            sum((j.debit - j.credit)) AS actual_expense
           FROM (finance.journal_entries j
             JOIN finance.accounts a_1 ON ((j.account_code = a_1.account_code)))
          WHERE (((a_1.account_type)::text = 'Expense'::text) AND (j.entry_date >= '2025-04-01'::date) AND (j.entry_date < '2026-04-01'::date))
          GROUP BY j.department_id, (date_trunc('month'::text, (j.entry_date)::timestamp with time zone))
        )
 SELECT b.budget_month,
    b.department_id,
    d.department_name,
    b.budget_amount,
    COALESCE(a.actual_expense, (0)::numeric) AS actual_expense,
    (COALESCE(a.actual_expense, (0)::numeric) - b.budget_amount) AS variance_amount,
    round(((100.0 * (COALESCE(a.actual_expense, (0)::numeric) - b.budget_amount)) / NULLIF(b.budget_amount, (0)::numeric)), 2) AS variance_pct,
        CASE
            WHEN (COALESCE(a.actual_expense, (0)::numeric) > b.budget_amount) THEN 'Over Budget'::text
            WHEN (COALESCE(a.actual_expense, (0)::numeric) < b.budget_amount) THEN 'Under Budget'::text
            ELSE 'On Budget'::text
        END AS budget_status
   FROM ((finance.budgets b
     JOIN finance.departments d ON ((b.department_id = d.department_id)))
     LEFT JOIN actuals a ON (((b.department_id = a.department_id) AND (b.budget_month = a.budget_month))));


--
-- Name: vw_department_variance; Type: VIEW; Schema: reporting; Owner: -
--

CREATE VIEW reporting.vw_department_variance AS
 SELECT department_id,
    department_name,
    sum(budget_amount) AS total_budget,
    sum(actual_expense) AS total_actual,
    sum(variance_amount) AS total_variance,
    round(((100.0 * sum(variance_amount)) / NULLIF(sum(budget_amount), (0)::numeric)), 2) AS variance_pct,
    count(*) FILTER (WHERE (budget_status = 'Over Budget'::text)) AS over_budget_months,
    count(*) FILTER (WHERE (budget_status = 'Under Budget'::text)) AS under_budget_months,
        CASE
            WHEN (sum(variance_amount) > (0)::numeric) THEN 'Over Budget'::text
            WHEN (sum(variance_amount) < (0)::numeric) THEN 'Under Budget'::text
            ELSE 'On Budget'::text
        END AS overall_status
   FROM reporting.vw_budget_vs_actual
  GROUP BY department_id, department_name;


--
-- Name: accounts accounts_pkey; Type: CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.accounts
    ADD CONSTRAINT accounts_pkey PRIMARY KEY (account_code);


--
-- Name: budgets budgets_budget_month_department_id_key; Type: CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.budgets
    ADD CONSTRAINT budgets_budget_month_department_id_key UNIQUE (budget_month, department_id);


--
-- Name: budgets budgets_pkey; Type: CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.budgets
    ADD CONSTRAINT budgets_pkey PRIMARY KEY (budget_id);


--
-- Name: departments departments_department_name_key; Type: CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.departments
    ADD CONSTRAINT departments_department_name_key UNIQUE (department_name);


--
-- Name: departments departments_pkey; Type: CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.departments
    ADD CONSTRAINT departments_pkey PRIMARY KEY (department_id);


--
-- Name: journal_entries journal_entries_pkey; Type: CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.journal_entries
    ADD CONSTRAINT journal_entries_pkey PRIMARY KEY (line_id);


--
-- Name: idx_budget_month; Type: INDEX; Schema: finance; Owner: -
--

CREATE INDEX idx_budget_month ON finance.budgets USING btree (budget_month);


--
-- Name: idx_journal_account; Type: INDEX; Schema: finance; Owner: -
--

CREATE INDEX idx_journal_account ON finance.journal_entries USING btree (account_code);


--
-- Name: idx_journal_date; Type: INDEX; Schema: finance; Owner: -
--

CREATE INDEX idx_journal_date ON finance.journal_entries USING btree (entry_date);


--
-- Name: idx_journal_department; Type: INDEX; Schema: finance; Owner: -
--

CREATE INDEX idx_journal_department ON finance.journal_entries USING btree (department_id);


--
-- Name: budgets budgets_department_id_fkey; Type: FK CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.budgets
    ADD CONSTRAINT budgets_department_id_fkey FOREIGN KEY (department_id) REFERENCES finance.departments(department_id);


--
-- Name: journal_entries journal_entries_account_code_fkey; Type: FK CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.journal_entries
    ADD CONSTRAINT journal_entries_account_code_fkey FOREIGN KEY (account_code) REFERENCES finance.accounts(account_code);


--
-- Name: journal_entries journal_entries_department_id_fkey; Type: FK CONSTRAINT; Schema: finance; Owner: -
--

ALTER TABLE ONLY finance.journal_entries
    ADD CONSTRAINT journal_entries_department_id_fkey FOREIGN KEY (department_id) REFERENCES finance.departments(department_id);


--
-- PostgreSQL database dump complete
--

\unrestrict hzHGUnMPjA3bHLLmLUqbA5R5fbYcq74RVyTPERr8b1tKChyj6UF8wnwNh2KY3DK

