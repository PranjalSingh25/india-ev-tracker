# Ecosystem map: who owns which lever

The job description names four workstreams this tracker does not cover quantitatively:
zero-emission trucks, battery circularity, public transport electrification, and state- and
city-level technical assistance. They are absent because the monthly data does not exist at usable
quality, not because they are unimportant. Leaving them out silently would hide the tracker's
boundary.

**Status: qualitative. Nothing here is a data finding.** Departmental ownership below the nodal
department is general knowledge and is marked **needs confirmation**, because that is the kind of
claim that reads as authoritative and is often wrong by one reorganisation.

---

## 1. The four workstreams, by state

### Zero-emission trucks

| | Delhi | Maharashtra | Karnataka |
|---|---|---|---|
| Policy hook | N1 purchase incentive of Rs 1,00,000 in year 1, plus Rs 50,000 on scrapping (S013, cl 4.4, 4.6.4) | 20–25% of new goods carriers electric by 2030 (S002) | No purchase incentive; capital subsidy available to goods vehicle manufacturers (S003) |
| Data available | VAHAN N1 registrations by fuel | Same | Same |
| Why it is not in the tracker | N1 monthly volumes are small enough that month-to-month movement is noise, and the N1 / L5N / "goods carrier" boundary is not consistent across views | | |
| What it would take | A quarterly series, plus an e-LCV price list, which is not published in one place | | |

Trucks are the highest-emission-per-vehicle segment and the weakest data segment. Forty
registrations a month plotted as a trend would suggest a precision the data does not have.

### Battery circularity

| | Delhi | Maharashtra | Karnataka |
|---|---|---|---|
| Policy hook | Battery recycling and disposal appear as a supporting system in the policy (S013, cl 1.4, **needs confirmation** against the notified text). No target and no instrument. | Recycling hubs in Mumbai, Pune, Nagpur and Sambhajinagar; ULB drop-off points (S002) | Swapping-network capital subsidy; recycling within the clean mobility clusters (S004) |
| Data available | None public at state level | None public at state level | None public at state level |
| What it would take | Battery chemistry mix by vehicle class, average pack life, and a collection-rate denominator. None of the three is published. | | |

This is a blind spot for every state and for every tracker, not only this one. A proxy metric here
would be a guess with a decimal point.

### Public transport electrification

| | Delhi | Maharashtra | Karnataka |
|---|---|---|---|
| Policy hook | School bus fleet electrification target (S013, cl 8.3) | 40% of buses electric in six cities by 2030; e-bus subsidy up to Rs 20 lakh (S002) | Not in the clean mobility policy; sits with the transport corporations |
| Central scheme | PM E-DRIVE e-bus allocation, **needs confirmation from the scheme guidelines** | Same | Same |
| Data available | Parliament replies give sanctioned, delivered and operating counts by state, each with its own as-of date | Same | Same |
| Why it is not in the tracker yet | The bus tab is empty. The replies are inconsistent about what they report. | | |

This is the most tractable of the four gaps. Three Parliament replies would fill it, and the
as-of-date discipline in `definitions.md` §7 already covers the reporting problem.

### State and city technical assistance

| | Delhi | Maharashtra | Karnataka |
|---|---|---|---|
| Nodal department for EV policy | Transport Department, EV Cell (S013) | Transport Department (S002) | Commerce and Industries Department (S003) |
| Electricity regulator | DERC, **needs confirmation** | MERC, **needs confirmation** | KERC, **needs confirmation** |
| Distribution utility | DISCOM(s) serving NCT, **needs confirmation** | MSEDCL and others, **needs confirmation** | BESCOM and others, **needs confirmation** |
| Urban transport body | **Needs confirmation** | MMRDA / municipal corporations, **needs confirmation** | BMTC / Directorate of Urban Land Transport, **needs confirmation** |

The tariff levers sit with the regulator and the DISCOM, not with the transport department that
writes the EV policy. Ministry of Power rules set the structure (0.8× ACoS in solar hours, 1.2×
outside, S006), but the absolute number is a state commission decision. That split is why EV
electricity tariffs differ across states and why the TCO model is sensitive to them.

---

## 2. Overlap with this tracker

| Workstream | Overlaps with | Reuse available |
|---|---|---|
| Zero-emission trucks | Registrations (N1), TCO model | The TCO structure transfers; only the inputs change |
| Battery circularity | Charging tab | None. Different unit entirely. |
| Bus electrification | Policy matrix, bus tab | The as-of-date discipline from the charging tab |
| State technical assistance | Policy matrix, tariff inputs | The whole policy matrix |

---

## 3. Next version

1. Fill the bus tab first. Three Parliament replies, one sitting, and the highest ratio of
   completeness to effort.
2. Add N1 as a quarterly series, with a note on why quarterly rather than monthly.
3. Do not build a circularity metric. Name the missing inputs instead.
4. Add the DISCOM and regulator to `sources.csv` for each state before the next TCO revision,
   because the tariff input is the model's weakest link.

---

## 4. Sources

Only the policy hooks above are sourced; ownership claims below the nodal department are not.

- S002: Maharashtra EV Policy 2025 summary, GR dated 23 May 2025
- S003: Karnataka Clean Mobility Policy 2025-30, Commerce and Industries Department, 11 February 2025
- S004: Invest Karnataka press note on the same policy, 14 February 2025
- S006: Ministry of Power charging infrastructure guidelines and amendments
- S013: Delhi Electric Vehicles Policy 2026, gazette notification of 30 June 2026
