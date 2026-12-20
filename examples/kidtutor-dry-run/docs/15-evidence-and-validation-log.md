# Evidence and Validation Log

> 3-line summary: [number of sources and connector reads] · [weakest evidence behind the biggest decision] · [open limitations]
> Audit trail of everything researched, read, calculated, validated and cross-questioned in building this blueprint. Append-only. If a claim is marked 🔎 in any doc, its ID is here.
> **Privacy:** this log may reference internal systems and documents. Keep it private. Contents of connector reads are never copied here, only identifiers and summaries.
> **TEST RUN: U- entries below are SIMULATED persona answers (fictional founder), not real user evidence.** E-, V- and VAL- entries are real tool results.
> Protocol: see the skill's `references/evidence-and-validation.md`. **Never edit or delete an existing entry**; append a new entry that supersedes it (the index script enforces this).

## 0. Summary (refreshed at each phase end and at final audit)
| Item | Count |
|---|---|
| Web searches / fetches (E-) | |
| Connector reads (C-) | |
| User-provided evidence (U-) | |
| Calculations / analyses (V-) | |
| Validation checks (VAL-) | pass / partial / fail: |
| Cross-questions (X-) | contradictions found / resolved / parked: |
| Limitations (L-) | open: |
| Evidence grade mix | A: B: C: D: |
| Items past recheck date | |
**Weakest evidence behind the biggest decision:** [decision D-… rests on … (grade/status); to strengthen: …]

## 1. Web research log (E-)
| ID | Date accessed | Phase | Question | Tool + query / URL | Source (title, publisher, URL, pub. date) | Grade | Finding (paraphrase) | Effect on project | Status | Used in | Recheck by | Seal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E-001 | 2026-10-31 | 7 compass | DPDP Act child-specific duties for a tutor app, ages 10-17 | web_search: India DPDP Act 2023 children verifiable parental consent section 9 tracking | Law-firm and blog articles (Khurana and Khurana, Mondaq, KSK, CyberPeace); Indian Kanoon mirror of s.9 | C | Under-18s need verifiable parent/guardian consent; tracking, behavioural monitoring and targeted ads directed at children are prohibited, with exemptions notifiable | Ages 10-17 are all children under DPDP; analytics/remarketing SDK conflicts with s.9(3) unless exempt | cross-checked | 16 s3; X-001 | 2026-11-30 | 03c1b6ebef |
| E-002 | 2026-10-31 | 7 compass | When were DPDP Rules notified and when do duties start? | web_search: PIB DPDP Rules 2025 notified phased implementation | Mondaq, Outlook Business, Wikipedia, SS Rana, ANI/Tribune; sources disagree 13 vs 14 Nov 2025 | C | Rules notified Nov 2025 with 12-18 month phasing; notification date reported as 13 or 14 Nov | Timeline matters: product launches before the main duties start | single-source | 16 s3 | 2026-11-30 | 7b69619f8f |
| E-003 | 2026-10-31 | 7 compass | Official source for DPDP Rules notification and children's provisions | web_search (extended): pib.gov.in DPDP Rules 2025 press release | PIB press releases PRID 2190014, 2190655; India Code entry (published 13-11-2025) | A | Official PIB pages and India Code entry located; India Code lists publication date 13-11-2025, PIB announces 14 Nov | Explains the date conflict: gazette publication vs press announcement | primary-confirmed | 16 s3 | 2026-11-30 | 9048b67c0e |
| E-004 | 2026-10-31 | 7 compass | What does the government's own summary say on children, penalties, timing, rights? | web_fetch: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2190655&reg=48&lang=2 | PIB Backgrounder 'DPDP Rules, 2025 Notified', Ministry of Electronics and IT, 17 Nov 2025 | A | 18-month phased compliance; verifiable parent/guardian consent for children unless essential services such as healthcare, education or real-time safety; child-related violations up to INR 200 crore; access/erasure requests answered within 90 days | Confirms child consent duty and high penalty ceiling; 'education' carve-out wording is broad but its scope for a B2C app is unclear | primary-confirmed | 16 s3, s6; Q-001 | 2026-11-30 | c32d14ce4f |
| E-005 | 2026-10-31 | 7 compass | Exact commencement of children-related rules (Rule 1) | web_search: meity DPDP Rules pdf Rule 1 short title and commencement | dpdpa.com (Rule 1(4) text), dpdp.myndsolution.com wiki citing G.S.R. 846(E)/843(E), SCC Online, Mondaq, Taxmann | B | Rules 3 and 5-16 (consent notices, security, breach, children, etc.) start 18 months after gazette publication, reported as 13 May 2027 (one source says 14 May); rule 4 one year | Duties bite about six months after today; design now, launch plan must account for it | cross-checked | 16 s3, s15 | 2026-11-30 | 9cc3f5c34c |
| E-006 | 2026-10-31 | 7 compass | US federal rule for children under 13: current COPPA Rule dates and scope | web_search: FTC COPPA Rule amended final rule effective date compliance deadline | Federal Register 2025-05904 (primary) plus law-firm summaries (Mondaq, Finnegan, NatLawReview, Skadden) | A | Amended COPPA Rule effective 23 June 2025; compliance by 22 April 2026 except some provisions; law firms add separate consent for third-party disclosure and note a Feb 2026 FTC policy statement on age-verification data | US users under 13 (the 10-12 slice) need verifiable parental consent; deadline has already passed | cross-checked | 16 s3 | 2026-11-30 | d382aaf5e4 |
| E-007 | 2026-10-31 | 7 compass | Read the primary COPPA Rule notice (90 FR 16918) for scope and dates | web_fetch: https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule | Federal Trade Commission, Final rule amendments, Federal Register 90 FR 16918, published 22 April 2025 | A | Operators of services directed to children, or with actual knowledge they collect personal info from children under 13, need notice and verifiable parental consent; mixed-audience services must age-screen neutrally; ed-tech/school provisions were NOT finalized (FTC enforces under existing guidance); biometric identifiers incl. voiceprints now count as personal information | KidTutor is likely child-directed for under-13 users; voice features later would add voiceprint risk; no school-authorization shortcut | primary-confirmed | 16 s3, s6 | 2026-11-30 | 101233c449 |
| E-008 | 2026-10-31 | 3 AI fit | Current Claude model options and list prices | web_search: Claude API pricing per million tokens Sonnet 5.5 Haiku 5.5 prompt caching | Official platform.claude.com docs plus blogs (eesel, apidog, developersdigest, aipricing.guru, techenclave); sources conflict on Sonnet 5.5 cache-read price (0.20 vs 0.10) | C | Sonnet 5.5 about 2/10 USD per MTok in/out; Haiku 5.5 from 0.10/0.50 (price rises above 100K-token prompts); cache read price reported as both 0.20 and 0.10 | Model routing can cut cost about 20x on simple turns; caching savings uncertain | single-source | 03 s3, s7; V-001 | 2026-11-30 | e072398255 |
| E-009 | 2026-10-31 | 3 AI fit | Official input/output prices for the current lineup | web_fetch: https://platform.claude.com/docs/models/sonnet-5/whats-new-sonnet-5 (redirected to docs/en/models/sonnet-5/overview) | Claude Platform Docs, model lineup table (Fable 5.1 10/50, Opus 5.5 4/20, Sonnet 5.5 2/10, Haiku 5.5 from 0.10/0.50 per MTok) | A | Official lineup prices confirmed; page is the legacy Sonnet 5 page so its cache-read price (0.20) is not proof for Sonnet 5.5 | Base cost model uses these prices; caching excluded from base case | primary-confirmed | V-001; 03 s3 | 2026-11-30 | 894fd81f55 |

### Null and inconclusive searches
| ID | Date | Queries tried | Result | What we concluded (and its limit) | Seal |
|---|---|---|---|---|---|

## 2. Connector / MCP log (C-)
| ID | Date | Connector + tool | Action | Object (title / ID / key, not contents) | Why (request or consent) | What we learned | Sensitivity | Copied into docs | Status | Seal |
|---|---|---|---|---|---|---|---|---|---|---|
| C-001 |  |  |  |  |  |  |  | summary only |  |  |

## 3. User-provided evidence (U-)
| ID | Date | What the user provided | How used | Corroborated by | Contradictions | Seal |
|---|---|---|---|---|---|---|
| U-001 | 2026-10-31 | [SIMULATED] Product: AI tutor 'KidTutor' for students aged 10 to 17, bought by parents (B2C subscription), web and mobile | Compass axes 1,5 | none | none | d6146dcac6 |
| U-002 | 2026-10-31 | [SIMULATED] Users in India, the UK and several US states; sign-up open to anyone; EU users 'maybe later' | Compass axis 1; reach | none | none | 79dd7300a2 |
| U-003 | 2026-10-31 | [SIMULATED] Company registered in Singapore; team and contractors in India | Compass axis 4 | none | none | ac5cee443c |
| U-004 | 2026-10-31 | [SIMULATED] Data: child name, age, parent email, chat history with the tutor, learning progress; text only; no biometrics | Compass axis 2 | none | none | 7dbadab25f |
| U-005 | 2026-10-31 | [SIMULATED] Third-party LLM API; cloud and region undecided; analytics SDK planned; AI gives study help and quiz grading, no high-stakes decisions yet | Compass axes 3,5 | none | none | a58e3d41b0 |

## 4. Data-backed analyses (V-)
| ID | Date | What was computed | Inputs (with ids) | Method / formula | Result | Assumptions | Reproduce | Sanity check | Sensitivity | Seal |
|---|---|---|---|---|---|---|---|---|---|---|
| V-001 | 2026-10-31 | Monthly model cost for KidTutor: Sonnet only vs Haiku only vs 80/20 routing | Prices E-009; volumes A-001..A-004 (simulated: 20k MAU, 12 sessions, 10 turns, 1500 in / 350 out tokens) | turns x tokens x price per MTok; no caching, no batch | Sonnet about 15.6k USD/month (0.78 per student); Haiku about 0.78k (0.039); 80/20 routed about 3.7k (0.19) | All volumes simulated; Haiku prompt under 100K tokens; no retries or agent loops | python docs/analysis/cost_model.py | second method per-turn cost x turns matches Sonnet total | routed 1.9k to 7.5k at 0.5x to 2x volume | 5785e12dcb |

## 5. Validation checks (VAL-)
| ID | Date | Check type | Scope | Method | Result | Findings | Action | Re-run when | Seal |
|---|---|---|---|---|---|---|---|---|---|
| VAL-001 | 2026-10-31 | Numeric sanity | V-001 | Recomputed Sonnet total by per-turn price times turns | pass | Totals agree | none | prices or volumes change | b19e0dee79 |
| VAL-002 | 2026-10-31 | Cross-source | E-001/E-002/E-009 prices | Compared 8 third-party pages with official lineup table | partial | Input/output agree; cache-read conflicts | L-004 logged; caching excluded from base case | before relying on caching | dbda5d5aee |
| VAL-003 | 2026-10-31 | Source support (correction) | Corrects VAL-002 scope text | Re-read log: VAL-002 scope should cite E-008 and E-009 (price sources), not E-001/E-002 | pass | Typo in VAL-002 scope; no effect on result | This entry supersedes the scope wording in VAL-002; VAL-002 left untouched | never | 8c9c87bf78 |
| VAL-004 | 2026-11-07 | Integrity | Evidence log format | evidence_log.py upgrade: added the Seal column | pass | Sealed 24 existing entries. They were sealed retroactively, so the seals say nothing about edits before today; git history does | None | Never | 22e8a1fe2c |

## 6. Cross-question log (X-)
| ID | Date | Phase(s) | Trigger | Question asked | User's answer | Outcome | Docs changed | Seal |
|---|---|---|---|---|---|---|---|---|
| X-001 | 2026-10-31 | 7 compass | analytics SDK planned for a child audience (hidden dependency) | You plan an analytics SDK; does it track behaviour or support remarketing? Under child-data rules that may be prohibited, not just regulated. | [SIMULATED] Product analytics plus remarketing audiences | revised: drop remarketing; analytics limited to non-identifying aggregates pending counsel (Q-001) | 16 s6 (not yet written) | 92381dd097 |

## 7. Limitations and unverified items (L-)
| ID | Item | Why unverified | Impact | Plan | Owner | Seal |
|---|---|---|---|---|---|---|
| L-001 | Gazette/Rules text not opened (egazette PDF and MeitY PDF) | fetch tool only opens URLs returned as search results; PDFs not returned; read via mirrors and wikis (grade B/C) | Commencement dates and rule numbers rest on secondary mirrors; low risk but load-bearing | Search again for the gazette PDF or have counsel confirm; recheck before launch | counsel / maintainer | f202cda81e |
| L-002 | Scope of 'education' exemption for a B2C tutoring app | PIB says essential services such as healthcare, education or real-time safety; secondary sources describe exemptions for educational institutions under the Fourth Schedule | Decides whether tracking/behavioural analytics could ever be allowed; high impact | Counsel review; assume NO exemption in baseline design | counsel | 7a042018da |
| L-003 | Fetch limit parameter did not cap a very large page (Federal Register notice returned in full) | tool behaviour, not a source problem | Context cost: one fetch consumed a large share of the session budget | Skill should prefer targeted search queries for specific facts and warn before fetching long legal documents | maintainer | 125fd619fb |
| L-004 | Sonnet 5.5 cache-read price unresolved (0.20 on official legacy page vs 0.10 on several third-party pages) | Sonnet 5.5 model page and full pricing page were not opened; third parties conflict | Caching savings could differ 2x; base cost model excludes caching, so total is unaffected | Search for the Sonnet 5.5 model page, fetch, and log before relying on caching | maintainer | 67f7dd6394 |
| L-005 | US-only inference price multiplier (1.1x) reported by one third-party blog only | not on any page I opened | Matters if residency rules force regional processing | Verify on the official pricing page before use | counsel/maintainer | c91162270a |

## 8. Citation ledger (claims → evidence)
| Claim (short) | Doc and section | Evidence ids | Grade / status | Load-bearing? | Recheck by |
|---|---|---|---|---|---|

## 9. Assumption validation status
| Assumption | Validation evidence | Result | Date | Changes made |
|---|---|---|---|---|
| A-001 | | confirmed / refuted / inconclusive | | |

## 10. Recheck schedule
| Evidence ids | Why it decays | Recheck by | Owner |
|---|---|---|---|
Models, prices, limits (30 days) · libraries (30 days) · regulations (90 days and pre-launch) · competitors (90 days) · case studies (12 months).

## 11. Final audit (Phase 11)
- [ ] Every 🔎 claim has an existing ID
- [ ] Load-bearing claims were opened from the primary source (not snippet only)
- [ ] Single-source, grade C/D, and unverified items behind key decisions are flagged to the user
- [ ] Items past recheck date listed
- [ ] No secrets, personal data, or confidential content in this log
- [ ] Summary (section 0) refreshed
Auditor: Claude · Date: · Notes for the user: [spot-check these entries; get expert review for legal/medical/financial/safety/compliance claims]

<!-- chalkline-seals: E=894fd81f55/9 N=-/0 C=-/0 U=a58e3d41b0/5 V=5785e12dcb/1 VAL=22e8a1fe2c/4 X=92381dd097/1 L=c91162270a/5 -->
