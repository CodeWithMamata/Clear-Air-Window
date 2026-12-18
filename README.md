# Clear-Air-Window
Smart Winter Outdoor &amp; Health Decision Agent comparing air quality, data freshness and safe time windows using Python, Open-Meteo Air Quality API (with JSON Fallback), and AWS 
## Workflow
- **Inputs:** City, time slot / comparison options, and sensitivity mode (`Heavy Activity / Sports` or `Elder / Sensitive`)
- **Data source:** Open-Meteo Air Quality API + local JSON fallback (with data freshness/staleness check)
- **Decision:** Risk level, safest time window, indoor backup, and winter care tip
- **Cloud & Submission:** AWS Lambda + S3/DynamoDB, GitHub repo, writeup, and `< 3 min` demo video
