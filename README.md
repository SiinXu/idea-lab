# Idea Lab

<p align="center">
  <img src=".github/readme/banner.webp" alt="Idea Lab homepage hero" width="100%">
</p>

<p align="center">
  [![Live](https://img.shields.io/badge/live-ideas.incidental.site-2f4f3e?style=flat-square)](https://ideas.incidental.site/)
  ![Updates](https://img.shields.io/badge/updates-hourly-5a4a32?style=flat-square)
  ![License](https://img.shields.io/badge/license-unlicensed-555555?style=flat-square)
</p>

A private idea lab for one-person companies. Each idea ships with who pays, a 7-day MVP, money, automation, risks and a kill line.

**Live site:** [https://ideas.incidental.site/](https://ideas.incidental.site/) (served with `noindex` — this is a private lab, not a public catalogue)

The homepage currently lists **59 ideas**.


## Screenshots

<p align="center">
  <img src=".github/readme/desktop-light.webp" alt="Idea Lab on a desktop, light theme" width="78%">
  &nbsp;
  <img src=".github/readme/mobile-light.webp" alt="Idea Lab on a phone, light theme" width="20%">
</p>

<p align="center">
  <img src=".github/readme/desktop-dark.webp" alt="Idea Lab on a desktop, dark theme" width="78%">
</p>


## Highlights

- A full detail page for every idea (`/idea/<id>/`): business model, pricing assumptions, conservative/base/optimistic revenue, risks and kill criteria, a first-month plan, an automation pipeline and a prompt pack
- A hotspots stream and a heat view that track what is moving
- Ten-locale UI; non-Chinese text for generated summaries is machine-translated with Argos and labelled as such
- Greenfield write-ups with longer playbooks sit alongside shorter sparks

## Data sources and licences

Hotspots are collected from public APIs and merged with stored data. Idea body copy and financial figures that are modelled in-repo are assumptions, not audited forecasts. Linked evidence stays with its original publisher. This repository does not ship a licence file.

## Tech stack

- Static pages under `docs/` (GitHub Pages) plus supporting Python build scripts
- Cloudflare Worker pieces for freshness where configured
- Argos Translate and OpenCC for offline locale text (no LLM in the unattended path)

## Auto-update

- **Hourly collect** (`12 * * * *`): `unattended-update.yml` pulls new hotspots, rebuilds heat and idea indexes with templates and Argos, then commits if anything changed. On collect failure the job keeps the last good files and still refreshes derived views. No bot session and no LLM.
- **Hourly watchdog** (`41 * * * *`): `freshness.yml` fails and opens a `stale-data` issue when the live `lastUpdated` is too old; the issue closes itself once data is fresh again. It does not generate content.
- **Monthly keepalive** (`11 8 1 * *`) so the scheduled workflows are not disabled for inactivity.

## Languages

Simplified Chinese, Traditional Chinese, English, Japanese, Korean, Malay, Vietnamese, French, Spanish and German.
