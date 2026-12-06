# splunk-app — WHOIS Data Center NRD for Splunk

Splunk app that loads the daily **newly registered domains** feed from WHOIS Data Center, so you can match them against DNS, proxy and email logs.

## Install
1. Copy the `wdc_nrd` folder to `$SPLUNK_HOME/etc/apps/`.
2. `cp wdc_nrd/local/wdc.conf.example wdc_nrd/local/wdc.conf` and set `api_key = YOUR_API_KEY`
   (paid API key: https://app.whoisdatacenter.com/sign-up).
3. In `default/inputs.conf` (or Settings → Data inputs → Scripts) enable `script://./bin/wdc_nrd.py`; set your index.
4. Restart Splunk.

## Events
Sourcetype `wdc:nrd`, one JSON event per domain: `domain_name`, `create_date`, `update_date`, `expiry_date`, `query_time`, `domain_registrar_name`, `registrant_country`.

## Example searches
Which of my users looked up a brand-new domain:
```
index=dns sourcetype=your_dns_logs
| lookup wdc_nrd_domains domain_name AS query OUTPUT create_date
| where isnotnull(create_date)
```
(create `wdc_nrd_domains` from `index=main sourcetype=wdc:nrd | table domain_name create_date | outputlookup wdc_nrd_domains.csv`)

## API used
`GET https://api.whoisdatacenter.com/v4/download/nrd?apiKey=YOUR_API_KEY&date=YYYY-MM-DD` — once a day; uses API credits.
