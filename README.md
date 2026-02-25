# Nexus Flow AI Lead Generation Agent

This repo now includes a lightweight AI lead-gen agent tailored for **Nexus Flow**.

## What it does
- Reads prospects from a CSV file
- Scores each lead against Nexus Flow's ICP
- Keeps only qualified leads above a score threshold
- Generates a personalized outreach draft for each qualified lead
- Exports results to JSON (ready for CRM import or website workflows)

## Files
- `lead_gen_agent.py` — main agent logic
- `prospects_sample.csv` — sample leads to test locally
- `qualified_leads.json` — output file created after a run

## Quick demo
From the project root:

```bash
python3 lead_gen_agent.py --input prospects_sample.csv --output qualified_leads.json --min-score 60
```

Then open `qualified_leads.json` to review:
- lead score
- reason for qualification
- email subject/body draft

## How it works (pipeline)
1. **Ingest**: load prospects from CSV.
2. **Score**:
   - industry fit
   - company size fit
   - high-intent pain signals (e.g., manual triage, slow follow-up)
   - contactability (email present)
3. **Prioritize**: sort by highest score, keep only `score >= min-score`.
4. **Personalize**: generate outreach copy tied to company pain points + tech stack.
5. **Export**: write all qualified leads to JSON.

## How to use this for your website (`www.nexusflow.irish`)
Use this as your backend lead-qualification engine:

1. **Capture form submissions** on your site (name, email, company, industry, team size, pain point).
2. **Append each submission** to a CSV or database table with the same fields as `prospects_sample.csv`.
3. **Run the agent on a schedule** (every 15 min or hourly) using cron or your hosting task runner.
4. **Push qualified leads** from `qualified_leads.json` into your CRM (HubSpot/Pipedrive/Salesforce).
5. **Auto-send outreach draft** to your sales inbox or sequence tool for approval.

## Example website mapping
When someone submits your contact form:
- `company` -> company name field
- `industry` -> dropdown
- `company_size` -> team size field
- `pain_points` -> free text from "What is your current lead-gen challenge?"
- `contact_name` / `contact_email` -> form identity fields

## Tuning tips
- Adjust target industries in `DEFAULT_ICP.target_industries`
- Change score cutoff with `--min-score`
- Add/remove buying signals in `DEFAULT_ICP.high_intent_signals`
- Customize outreach wording in `score_prospect()`

If you want, next step I can also add:
- direct HubSpot API push
- a webhook endpoint to score leads in real time
- automatic follow-up sequence generation
