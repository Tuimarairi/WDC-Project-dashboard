# Legal and regulatory mapping — Phase 1

**Status:** draft for TPU and Attorney-General review at Gate 1.
**Sources:** Public Financial Management (Procurement) Regulations 2021 (S.I. 205 of 2021) read in full from the gazetted text; Public Financial Management Act 2013, Part 9, read by OCR from a scanned copy (section numbers to be checked against an authoritative copy). Machine-readable rules: [`config/procurement-rules.yaml`](../config/procurement-rules.yaml).

## Summary

The Regulations already support the first thing Phase 2 delivers. Tenders must be advertised on a free public government website (reg 52(1)(b)), and tender documents may be issued as PDFs (reg 57(3)). So e-Notices can go live without legal change.

Electronic bidding cannot. Regs 57(5) and 61 require paper tenders in sealed envelopes, placed in a locked physical tender box and opened in public with prices written on a whiteboard. The Act leaves bid submission and opening to "prescribed procedures" (PFM Act Pt 9). So the fix is an **amendment to the Regulations**, which the Minister can make under the Act, not an amendment to the Act. That amendment is the critical path for Phase 3.

## Legal issues

| ID | Issue | Provisions | Blocks | Who decides |
| --- | --- | --- | --- | --- |
| LI-01 | Electronic submission and opening of tenders. Paper envelopes, a locked tender box, a public whiteboard opening; consulting proposals in two sealed envelopes. | reg 57(5), reg 61, Sch 8 paras 10-12; PFM Act Pt 9 | Phase 3 (e-Tendering, e-Evaluation) | Minister (amending regulation), drafted with AG and TPU |
| LI-02 | Electronic signatures. Contracts over SBD 100,000 need the accountable officer's signature and a **personal** countersignature by the Accountant-General or PS MOFT, with no delegation. Board resolutions, negotiation records and debrief minutes must also be signed. | reg 16(2)-(4), reg 26(6), reg 34(6), reg 65(3), reg 68(4) | Phase 4 (contract management); electronic board resolutions | AG opinion on whether electronic signatures satisfy these provisions |
| LI-03 | Newspaper advertising is still mandatory. The website is in addition to, not instead of, a national newspaper. | reg 52(1)(a), Sch 8 para 7(2), Sch 9 para 5(1) | Nothing; Phase 2 must record the newspaper publication date alongside the online notice | TPU (policy only, unless the Regulations are amended) |
| LI-04 | Payments and securities are paper or cash. Tender security over SBD 5M is a bank guarantee or bank cheque; asset-disposal security and payment are cash or bank cheque. | reg 54(2)(b), reg 57(4), Sch 9 paras 8, 10 | Phase 5 (e-payments, forward e-auctions) | Minister (amendment) and Central Bank / commercial banks (electronic guarantees) |
| LI-05 | Nothing is prescribed at or below SBD 10,000: no method, no award authority, and no rule for disposing of assets with scrap value up to SBD 10,000. | reg 4 ("simple procurement"), Sch 9 paras 2-3 | Routing of low-value purchases | TPU instruction, approved by the Accountant-General |
| LI-06 | Electronic records as the official record. Records must be kept "in an accessible manner" for at least 7 years; only the CTB interest register is expressly allowed in electronic form. | reg 88, reg 21(2)(a) | Phase 1 storage design (retention, disposal) | TPU with National Archives |
| LI-07 | A tender worth exactly SBD 5,000,000 falls between national (below 5M) and international (above 5M) competitive tendering. | reg 50(2)(a)-(b) | One value point; the system blocks it until ruled | TPU ruling now; correct at next amendment |
| LI-08 | Supplier registration is not required by the Regulations. Competitive tendering is open to all tenderers meeting the eligibility criteria. Making e-GP registration a precondition for bidding could become a barrier to competition. | reg 4 ("competitive tendering"), reg 10(1)(b), reg 66(3)(b) | Phase 2 (supplier registration) | TPU policy instruction; until then registration must be free, fast and optional for paper bidders |
| LI-09 | Drafting cross-reference errors (list below). The system encodes the evident intended meaning. | regs 4, 49, 53, 59, 62-63, 73, 75; Sch 1 | Nothing directly; risk of challenge | TPU to confirm the intended meaning now; correct at next amendment |
| LI-10 | Supplier panels. The RFI (S3) asks for pre-qualified lists and supplier panels, but reg 87(a) prohibits panels of preferred tenderers. Only period contracts are lawful, and only under regs 76-81. | reg 87(a), regs 76-81 | Panel features beyond period contracts | Minister, if SIG wants panels; otherwise the feature is limited to period contracts |
| LI-11 | The bid-waiver regulations point to the wrong regulations (reg 73(1) cites regs 76-77; reg 75(1)(a)(ii) cites reg 76). The grounds are clearly reg 74 and the process reg 75. | regs 73-75 | Nothing; encoded as intended | Part of LI-09 |
| LI-12 | Which FIDIC form for works above SBD 2.5M: reg 9(2) names the Conditions of Contract for Construction (2nd ed., 2017); Sch 2(g)(i) names FIDIC Short Form contracts. | reg 9(2), Sch 2 | Template library (Phase 2-3) | TPU |
| LI-13 | The 21-day minimum for transport works above SBD 5M never applies: works above SBD 5M must use international tendering, which has a 45-day minimum. | Sch 5 para 4, reg 50(2)(b)(i), reg 53 | Nothing; 45 days prevails | TPU to confirm |
| LI-14 | Conflict-of-interest declarations cover CTB and MTB members only. The RFI (S4) asks for declarations by evaluation committee members, and reg 40(4) requires their independence. | regs 21, 22, 31, 40(4) | Phase 3 (e-Evaluation) | TPU instruction extending declarations to evaluation committees |
| LI-15 | All procurement communications must be "in writing" and in English. Confirm that system messages and e-mail count as writing; SMS alerts (RFI S9) should be informational only. | reg 89 | Phase 2 notifications | AG opinion |

### LI-09: drafting errors found

| Where | Text says | Evidently means |
| --- | --- | --- |
| reg 4, "Tender Evaluation Committee" | regulation 41 | regulation 39 |
| reg 4, "Treasury Procurement Unit" | regulation 39 | regulation 37 |
| reg 4, "Vendor Assessment Panel" | regulation 43 | regulation 41 |
| reg 49, "tender envelope" | regulation 59(5)(b) | regulation 57(5)(b) |
| reg 73(1) | regulations 76 and 77 | regulations 74 and 75 |
| reg 75(1)(a)(ii) | regulation 76 | regulation 74 |
| regs 62(1), 63 | "Technical Evaluation Committee" | Tender Evaluation Committee (reg 39) |
| reg 47(2)(a) | "MOFT Budget Unite" | MOFT Budget Unit |
| regs 30, 53, 59 | subregulation (2) appears two or three times | sequential numbering |
| Sch 1 para 1 | four steps all lettered (j) | (j) to (m) |

## What Phase 1 configures, by legal area

| Area | Provisions | Where it lives | Phase |
| --- | --- | --- | --- |
| Value thresholds and methods | regs 4, 50, 54, Sch 9 | `bands.method_goods_works_non_consulting`, `bands.asset_disposal` | 1 (config), 2-3 (workflow) |
| Award authority and prerequisites | regs 15(2), 19, 29 | `bands.award_authority` | 1, 3 |
| Signatures and countersignatures | regs 16, 72(2)(b) | `bands.contract_signature` | 1, 4 |
| Securities | reg 4, reg 54 | `bands.tender_security`, `bands.performance_security` | 1, 3 |
| Statutory periods | regs 53-55, 59, 60, 66, 67, 70; Sch 8 para 7 | `timelines` | 1, 2-3 |
| Roles and boards | regs 18-44 | `roles`, `boards`; Keycloak realm | 1 |
| Separation of duties | regs 16(4), 22, 31, 39(6), 40(3), 66(1) | `separation_of_duties` | 1 (encoded), 3 (enforced) |
| Prohibitions | reg 47(1)(d), 53(4), 61(8), 87; PFM Act Pt 9 | `prohibitions` | 2-3, 5 (red-flag analytics) |
| Transparency and publication | regs 19(2)(j), 25, 33, 52, 67, 68; Sch 1 para 3 | `transparency` | 2 |
| Confidentiality | regs 40(4)(c), 85, 90(2); Sch 8 para 13 | `confidentiality` | 3 |
| Records and communications | regs 21, 88, 89 | `records`; storage buckets | 1 |
| Planning | regs 45-48 | `calendar_rules` | 2 (planning module) |

## Questions for the Gate 1 workshop

1. Will the Minister amend the Regulations to permit electronic submission and opening (LI-01)? Phase 3 cannot start until this is at least drafted.
2. Does Solomon Islands law recognise electronic signatures for regs 16, 26(6) and 34(6) (LI-02)? If not, Phase 4 keeps a wet-ink countersignature step.
3. Should e-GP registration ever be compulsory for bidders (LI-08)?
4. What applies at or below SBD 10,000 (LI-05), and at exactly SBD 5,000,000 (LI-07)?
5. Which FIDIC form applies above SBD 2.5M (LI-12)?
6. Do provincial governments come into scope (RFI T1)? They are loaded but disabled.
7. Which data-protection and cross-border data rules apply to hosting? None were identified in the procurement framework; the AG should confirm.
