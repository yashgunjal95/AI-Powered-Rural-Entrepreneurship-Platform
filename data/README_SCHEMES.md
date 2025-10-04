# Government Schemes Database Documentation

## Overview

This document describes the structure and fields of the `schemes.json` file used by the AI-Powered Rural Entrepreneurship Platform.

## File Location

`data/schemes.json`

## Data Structure

The file contains a JSON array of scheme objects. Each scheme represents a government or NGO financing program available to rural entrepreneurs.

## Schema

Each scheme object contains the following fields:

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `id` | string | Unique identifier for the scheme | `"PMEGP-001"` |
| `title` | string | Official name of the scheme | `"Prime Minister's Employment Generation Programme"` |
| `target_audience` | string | Who can apply (demographics, categories) | `"Rural entrepreneurs, artisans, small manufacturers"` |
| `min_budget` | integer | Minimum loan/grant amount in INR | `100000` |
| `max_budget` | integer | Maximum loan/grant amount in INR | `2500000` |
| `description` | string | Detailed description of the scheme, eligibility, and benefits | `"PMEGP provides financial assistance..."` |
| `link` | string | Official website URL for more information | `"https://www.kvic.gov.in/pmegp"` |

## Budget Ranges

All budget amounts are in Indian Rupees (INR). Common ranges:

- **Micro financing**: ₹50,000 - ₹5,00,000
- **Small business**: ₹5,00,000 - ₹25,00,000
- **Medium enterprise**: ₹25,00,000 - ₹1,00,00,000

## Target Audience Categories

Common categories include:
- Women entrepreneurs
- SC/ST communities
- Rural artisans
- Farmers and agri-entrepreneurs
- Self-help groups (SHGs)
- Youth entrepreneurs
- Micro and small enterprises (MSEs)

## Current Schemes

The demo database includes 6 schemes:

1. **PMEGP** - General entrepreneurship (₹1L - ₹25L)
2. **MUDRA** - Small business loans (₹50K - ₹10L)
3. **Stand-Up India** - SC/ST & women focus (₹10L - ₹1Cr)
4. **NABARD** - Agricultural innovation (₹2L - ₹50L)
5. **NRLM** - Self-help groups (₹50K - ₹5L)
6. **MSME** - Technology upgradation (₹5L - ₹1Cr)

## New Data Files

### Mentors Database (`mentors.json`)

Contains mentor profiles with fields:
- `id`, `name`, `expertise`, `language`, `location`
- `experience_years`, `success_stories`, `availability`
- `mentorship_areas`, `target_entrepreneurs`

### Marketplace Templates (`marketplace_templates.json`)

Platform-specific listing templates with:
- `platform`, `category`, `template_name`
- `required_fields`, `sample_data`, `integration_guide`

### Price Time Series (`price_timeseries_sample.csv`)

Historical price and demand data with columns:
- `date`, `product`, `category`, `price_per_kg`
- `demand_units`, `season`, `location`, `weather_condition`

## Data Sources

For production use, populate these files with data from:
- Ministry of MSME (https://msme.gov.in)
- NITI Aayog schemes portal
- State government entrepreneur programs
- NABARD rural financing schemes
- Startup India initiative
- District Industries Centers (DICs)

## Maintenance

- **Update frequency**: Quarterly recommended
- **Verification**: Cross-check with official government portals
- **Expansion**: Add regional/state-specific schemes for better coverage
- **Quality**: Ensure all links are active and information is current

---

For questions about scheme eligibility or application process, users should visit the official scheme websites listed in the `link` field.