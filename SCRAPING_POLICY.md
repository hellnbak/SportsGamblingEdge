# Scraping Policy

This project includes a restrictive scraping framework for permitted research sources.

The framework is designed to:

- Require domain allowlisting
- Respect robots.txt
- Use a clear user agent
- Rate-limit requests
- Save raw HTML snapshots for audit/debugging
- Fail closed on blocked access

The framework does not include and should not be modified to include:

- CAPTCHA solving
- Anti-bot bypass
- Geofence bypass
- Proxy rotation for evasion
- Login/session scraping
- Hidden/private API key extraction
- Access to private or undocumented endpoints without permission
- Automated betting

Only use the scraper against pages and domains you are authorized to access and collect.
