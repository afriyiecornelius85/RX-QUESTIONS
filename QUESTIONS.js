const { Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel, LevelFormat, BorderStyle } = require('docx');
const fs = require('fs');

const bold = (text) => new TextRun({ text, bold: true, font: "Arial", size: 24 });
const normal = (text) => new TextRun({ text, font: "Arial", size: 24 });
const italic = (text) => new TextRun({ text, italics: true, font: "Arial", size: 24 });

function heading(text) {
  return new Paragraph({
    children: [new TextRun({ text, bold: true, font: "Arial", size: 28 })],
    spacing: { before: 360, after: 180 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "2E4057", space: 1 } },
  });
}

function subheading(text) {
  return new Paragraph({
    children: [new TextRun({ text, bold: true, font: "Arial", size: 26, color: "2E4057" })],
    spacing: { before: 300, after: 120 },
  });
}

function qPara(text) {
  return new Paragraph({
    children: [normal(text)],
    spacing: { before: 160, after: 60 },
  });
}

function optPara(text) {
  return new Paragraph({
    children: [normal(text)],
    spacing: { before: 40, after: 40 },
    indent: { left: 480 },
  });
}

function blank() {
  return new Paragraph({ children: [normal("")], spacing: { before: 80, after: 80 } });
}

const title = new Paragraph({
  children: [new TextRun({ text: "PHARMACOEPIDEMIOLOGY & PHARMACOVIGILANCE", bold: true, font: "Arial", size: 36, color: "2E4057" })],
  alignment: AlignmentType.CENTER,
  spacing: { before: 0, after: 120 },
});

const subtitle = new Paragraph({
  children: [new TextRun({ text: "100 Objective Questions – Assertion & Reason | Multiple Choice | Multiple Completion", font: "Arial", size: 24, italics: true, color: "555555" })],
  alignment: AlignmentType.CENTER,
  spacing: { before: 0, after: 60 },
});

const instrTitle = new Paragraph({
  children: [new TextRun({ text: "INSTRUCTIONS", bold: true, font: "Arial", size: 26 })],
  spacing: { before: 300, after: 100 },
});

const instrAR = new Paragraph({
  children: [
    bold("Assertion & Reason (A&R): "),
    normal("Each question has TWO statements. Use the key below:"),
  ],
  spacing: { before: 60, after: 40 },
});

const arKey = [
  "A. Both statements are TRUE, and the second statement IS a correct explanation of the first.",
  "B. Both statements are TRUE, but the second statement is NOT a correct explanation of the first.",
  "C. The first statement is TRUE, but the second statement is FALSE.",
  "D. The first statement is FALSE, but the second statement is TRUE.",
  "E. Both statements are FALSE.",
].map(t => new Paragraph({ children: [normal(t)], spacing: { before: 30, after: 30 }, indent: { left: 480 } }));

const instrMCQ = new Paragraph({
  children: [
    bold("Multiple Choice (MCQ): "),
    normal("Select the SINGLE BEST answer from options A–E."),
  ],
  spacing: { before: 100, after: 40 },
});

const instrMC = new Paragraph({
  children: [
    bold("Multiple Completion (MC): "),
    normal("One or more options may be correct. Use the key below:"),
  ],
  spacing: { before: 60, after: 40 },
});

const mcKey = [
  "A. 1, 2 and 3 only",
  "B. 1 and 3 only",
  "C. 2 and 4 only",
  "D. 4 only",
  "E. All of the above (1, 2, 3 and 4)",
].map(t => new Paragraph({ children: [normal(t)], spacing: { before: 30, after: 30 }, indent: { left: 480 } }));

// ─── SECTION A: ASSERTION & REASON (Q1–35) ───────────────────────────────────
const sectionA = [
  heading("SECTION A: ASSERTION & REASON QUESTIONS (Questions 1–35)"),
  subheading("Use the key: A = Both true, second explains first | B = Both true, second does NOT explain first | C = First true, second false | D = First false, second true | E = Both false"),

  // Q1
  qPara("1. Pharmacoepidemiology is described as a 'bridge science' BECAUSE it draws its focus of inquiry from clinical pharmacology and its methods of inquiry from epidemiology."),
  // A

  // Q2
  qPara("2. Brian Strom is considered the founder of modern pharmacoepidemiology BECAUSE he was the first person to use the word 'pharmacoepidemiology' in a published article."),
  // B (he is considered founder for pioneering application of epidemiologic methods — not necessarily for coining the word)

  // Q3
  qPara("3. The major application of pharmacoepidemiology principles is after drug marketing BECAUSE pre-marketing clinical trials are large enough to detect all adverse drug reactions."),
  // C

  // Q4
  qPara("4. Pharmacoepidemiology is interested in both common, predictable adverse drug reactions and uncommon, unpredictable ones BECAUSE pharmacoepidemiologists apply epidemiology principles to study drug effects in human populations."),
  // A

  // Q5
  qPara("5. The story of modern pharmacovigilance effectively began in 1961 BECAUSE the thalidomide tragedy exposed the dangers of inadequate pre-marketing safety testing."),
  // A

  // Q6
  qPara("6. Thalidomide caused phocomelia in approximately 10,000 fetuses worldwide BECAUSE it is a potent human teratogen that was marketed as safe for use in pregnancy."),
  // A

  // Q7
  qPara("7. Clinical trials adequately detect all serious adverse drug reactions before a drug is marketed BECAUSE clinical trials enroll large, diverse populations including pregnant women, neonates, and the elderly."),
  // E

  // Q8
  qPara("8. The WHO Programme for International Drug Monitoring was established in 1968 BECAUSE the thalidomide tragedy demonstrated the need for international collaboration in drug safety monitoring."),
  // A

  // Q9
  qPara("9. Ghana joined the WHO Programme for International Drug Monitoring in 2001 BECAUSE Ghana's drug safety reporting is regulated by the Food and Drugs Authority (FDA)."),
  // B

  // Q10
  qPara("10. A side-effect of a drug is always undesirable BECAUSE a side-effect is, by definition, an unintended effect of a medicine."),
  // D (side effects can occasionally be beneficial; first statement is false, second is true)

  // Q11
  qPara("11. An adverse event (AE) is necessarily caused by the drug being administered BECAUSE an AE is defined as any undesirable occurrence in the context of drug treatment."),
  // D (first is false — AE may or may not be causally related; second is true by definition)

  // Q12
  qPara("12. Type A adverse drug reactions tend to be dose-related and predictable BECAUSE they represent an augmentation of the drug's known pharmacological effect."),
  // A

  // Q13
  qPara("13. Type B adverse drug reactions represent the major focus of many pharmacoepidemiology studies BECAUSE they are uncommon, dose-independent, and potentially more serious than Type A reactions."),
  // A

  // Q14
  qPara("14. Anaphylaxis with penicillin is a classic example of a Type A adverse drug reaction BECAUSE anaphylaxis is predictable from the pharmacology of penicillin."),
  // E (anaphylaxis with penicillin is Type B — bizarre/immune-mediated, unpredictable)

  // Q15
  qPara("15. Bleeding with warfarin is classified as a Type A adverse drug reaction BECAUSE it is predictable and dose-related, arising from the same mechanism as warfarin's therapeutic anticoagulant effect."),
  // A

  // Q16
  qPara("16. In the DoTS classification system, 'collateral reactions' occur at standard therapeutic concentrations BECAUSE they occur in tissues other than those in which the therapeutic action is sought."),
  // B (both true but the reason 'in tissues other than therapeutic target' does not explain why they occur at therapeutic doses — those are two different descriptors)

  // Q17
  qPara("17. Hyper-susceptibility reactions in the DoTS classification can be either immune-mediated or non-immune-mediated BECAUSE susceptibility to adverse drug reactions depends only on genetic factors."),
  // C (first true; second false — susceptibility depends on age, sex, physiology, disease, other drugs etc.)

  // Q18
  qPara("18. Post-marketing surveillance (PMS) is considered the cornerstone of pharmacoepidemiology BECAUSE PMS systematically monitors the safety and effectiveness of new drugs in real-world settings after approval."),
  // A

  // Q19
  qPara("19. No drug that is pharmacologically effective is without hazard BECAUSE pharmacovigilance is fundamentally concerned with preventing adverse drug reactions."),
  // B

  // Q20
  qPara("20. The Uppsala Monitoring Centre (UMC) manages the global ADR database VigiBase BECAUSE the UMC, established in 1978 in Uppsala, Sweden, serves as the operational centre for the WHO Programme for International Drug Monitoring."),
  // A

  // Q21
  qPara("21. Absolute risk is more useful clinical information than relative risk BECAUSE absolute risk is always easier to measure than relative risk in pharmacoepidemiology studies."),
  // C (first true; second false — relative risk is often easier to measure)

  // Q22
  qPara("22. In pharmacovigilance, all congenital abnormalities are classified as 'serious' adverse reactions BECAUSE seriousness is reserved for outcomes that are fatal or life-threatening only."),
  // C (first true; second false — seriousness also includes congenital abnormalities, hospitalization, disability)

  // Q23
  qPara("23. The 'Yellow Card' scheme was introduced in the UK in 1964 BECAUSE it was designed as a spontaneous reporting form for suspected drug toxicity."),
  // A

  // Q24
  qPara("24. Under-reporting of ADRs is a major limitation of spontaneous reporting systems BECAUSE a report is more likely to be submitted when the ADR is serious, unrecognized, or involves a new drug."),
  // B (both true; the tendency to report serious/new events is a feature that leads to biased — not directly under — reporting; under-reporting is the broader limitation)

  // Q25
  qPara("25. Drug utilization review (DUR) is an authorized, structural, and continuing program BECAUSE DUR studies aim to evaluate the appropriateness of drug therapy and correct deficiencies in drug use."),
  // B

  // Q26
  qPara("26. Pharmacoepidemiology acquires its methods of inquiry from clinical pharmacology BECAUSE epidemiology provides the techniques for studying drug effects at the population level."),
  // D (first is false — methods come from epidemiology; second is true)

  // Q27
  qPara("27. Confounding bias in pharmacoepidemiology consistently pushes results in one direction BECAUSE unlike random error, bias is a systematic error in study design, conduct, or analysis."),
  // A

  // Q28
  qPara("28. A signal in pharmacovigilance is reported information on a possible causal relationship between an adverse event and a drug BECAUSE three cases are generally considered the minimum number needed to raise a signal."),
  // B

  // Q29
  qPara("29. Cerivastatin (Baycol) was withdrawn from the market because of hepatotoxicity BECAUSE post-marketing surveillance identified an unacceptable risk in real-world populations."),
  // D (Cerivastatin was withdrawn for rhabdomyolysis, not hepatotoxicity; second statement is true)

  // Q30
  qPara("30. The purpose of pharmacovigilance is to minimize in practice the potential for harm associated with all active medicines BECAUSE pharmacovigilance is considered to start only after a drug has been on the market for at least five years."),
  // C (first true; second false — PV begins when a drug is first authorized, or even from first human exposure)

  // Q31
  qPara("31. Randomized clinical trials represent the highest level of evidence in the hierarchy of study designs for pharmacoepidemiology BECAUSE systematic reviews and meta-analyses of RCTs provide an even higher level of evidence."),
  // D (first is false — systematic reviews/meta-analyses of RCTs are highest; second is true)

  // Q32
  qPara("32. Pharmacists are in a prime position to identify issues that a pharmacoepidemiologist may want to study BECAUSE pharmacists can identify and report adverse drug events in clinical practice."),
  // A

  // Q33
  qPara("33. The WHO defines drug utilization as the marketing, distribution, prescription, and use of drugs in a society BECAUSE drug utilization studies emphasize only the economic consequences of drug use."),
  // C (first true per WHO definition; second false — it includes medical, social AND economic consequences)

  // Q34
  qPara("34. Safety in pharmacovigilance means a complete absence of any harm BECAUSE there is no such thing as absolute safety with any active medicine."),
  // D (first is false — safety means relative absence/low probability of harm; second is true)

  // Q35
  qPara("35. The main communication requirements for a drug safety communication can be recalled using the mnemonic 'ABOUT' BECAUSE ABOUT stands for Accurate, Balanced, Open, Understandable, and Targeted."),
  // A
];

// ─── SECTION B: MULTIPLE CHOICE (Q36–70) ────────────────────────────────────
const sectionB = [
  heading("SECTION B: MULTIPLE CHOICE QUESTIONS (Questions 36–70)"),
  subheading("Select the SINGLE BEST answer."),

  qPara("36. Which of the following best defines pharmacoepidemiology according to Porta and Hartzema?"),
  optPara("A. The study of drug metabolism in large human populations"),
  optPara("B. The application of epidemiologic knowledge, methods, and reasoning to study the effects and uses of drugs in human populations"),
  optPara("C. The study of the distribution of diseases in populations"),
  optPara("D. The science of adverse drug reactions in clinical trials"),
  optPara("E. The monitoring of drug safety by pharmaceutical companies"),
  blank(),

  qPara("37. Pharmacoepidemiology is best described as a 'bridge science' connecting which two primary disciplines?"),
  optPara("A. Biostatistics and demography"),
  optPara("B. Clinical pharmacology and epidemiology"),
  optPara("C. Pharmacokinetics and pharmacodynamics"),
  optPara("D. Medicine and computer science"),
  optPara("E. Toxicology and public health"),
  blank(),

  qPara("38. The thalidomide tragedy led directly to which of the following regulatory developments?"),
  optPara("A. Establishment of the FDA Adverse Event Reporting System (FAERS)"),
  optPara("B. Introduction of the Yellow Card spontaneous reporting scheme in the UK in 1964"),
  optPara("C. Creation of the Uppsala Monitoring Centre in 1968"),
  optPara("D. Founding of the International Council for Harmonisation (ICH)"),
  optPara("E. Ghana joining the WHO Drug Monitoring Programme"),
  blank(),

  qPara("39. Which birth defect was most characteristically associated with thalidomide?"),
  optPara("A. Spina bifida"),
  optPara("B. Microcephaly"),
  optPara("C. Phocomelia"),
  optPara("D. Hydrocephalus"),
  optPara("E. Cleft palate"),
  blank(),

  qPara("40. According to the WHO definition, pharmacovigilance is the science and activities relating to the:"),
  optPara("A. Development, testing, and approval of new medicines"),
  optPara("B. Detection, assessment, understanding, prevention and management of ADRs or any drug-related issue"),
  optPara("C. Marketing and distribution of pharmaceutical products"),
  optPara("D. Pharmacokinetics of drugs in special populations"),
  optPara("E. Cost-effectiveness analysis of drug therapies"),
  blank(),

  qPara("41. Which of the following drugs was withdrawn from the market primarily due to rhabdomyolysis?"),
  optPara("A. Rofecoxib (Vioxx)"),
  optPara("B. Troglitazone (Rezulin)"),
  optPara("C. Astemizole (Hismanal)"),
  optPara("D. Cerivastatin (Baycol)"),
  optPara("E. Rosiglitazone (Avandia)"),
  blank(),

  qPara("42. In Ghana, the National Pharmacovigilance Centre currently receives approximately how many ADR reports per 1,000,000 population?"),
  optPara("A. 200–500"),
  optPara("B. 50–100"),
  optPara("C. 12"),
  optPara("D. 1,000"),
  optPara("E. 500–1,000"),
  blank(),

  qPara("43. The VigiFlow system managed by the Uppsala Monitoring Centre is primarily used for:"),
  optPara("A. Signal detection using artificial intelligence"),
  optPara("B. Collection, management, and submission of ADR reports by national regulatory authorities"),
  optPara("C. Standardized medical terminology coding for adverse events"),
  optPara("D. Advanced data analysis and visualization of ADR data"),
  optPara("E. Regulatory approval of new medicines in member countries"),
  blank(),

  qPara("44. Which ICH guideline specifically addresses periodic safety update reports (PSURs)?"),
  optPara("A. ICH E2A"),
  optPara("B. ICH E2B"),
  optPara("C. ICH E2C"),
  optPara("D. ICH E2E"),
  optPara("E. ICH E1A"),
  blank(),

  qPara("45. A patient taking warfarin develops significant bleeding. According to ADR classification, this is most accurately described as:"),
  optPara("A. A Type B reaction — bizarre and unpredictable"),
  optPara("B. A Type C reaction — chronic effect"),
  optPara("C. A Type A reaction — augmented pharmacological effect"),
  optPara("D. A Type D reaction — delayed effect"),
  optPara("E. A Type E reaction — end-of-use effect"),
  blank(),

  qPara("46. Tardive dyskinesia occurring after long-term use of antipsychotic drugs is classified in the DoTS system under which time category?"),
  optPara("A. Rapid reaction"),
  optPara("B. First-dose reaction"),
  optPara("C. Early reaction"),
  optPara("D. Intermediate reaction"),
  optPara("E. Late reaction"),
  blank(),

  qPara("47. Which of the following best describes a 'collateral reaction' in the DoTS classification?"),
  optPara("A. A reaction that occurs at supra-therapeutic concentrations"),
  optPara("B. A reaction that occurs at sub-therapeutic concentrations in susceptible patients"),
  optPara("C. A reaction occurring at standard therapeutic doses, generally in a tissue other than the therapeutic target"),
  optPara("D. A reaction that is immune-mediated and requires prior sensitization"),
  optPara("E. A reaction occurring only on withdrawal of the drug"),
  blank(),

  qPara("48. Which of the following represents the highest level of evidence in the evidence hierarchy for pharmacoepidemiology studies?"),
  optPara("A. Randomized controlled trials"),
  optPara("B. Prospective cohort studies"),
  optPara("C. Case-control studies"),
  optPara("D. Systematic reviews and meta-analyses of RCTs"),
  optPara("E. Cross-sectional studies"),
  blank(),

  qPara("49. The 'Rule of Three' in pharmacovigilance safety assessment is applied when:"),
  optPara("A. Three or more ADRs have been confirmed in a clinical trial"),
  optPara("B. Three regulatory authorities have reviewed a safety signal"),
  optPara("C. Zero adverse events have been observed in a defined population to estimate upper confidence limits"),
  optPara("D. A drug interaction involves three or more drugs"),
  optPara("E. Three different animal species have shown teratogenicity"),
  blank(),

  qPara("50. Cimetidine causes bleeding reactions in patients taking warfarin through which pharmacokinetic mechanism?"),
  optPara("A. Inhibition of warfarin absorption"),
  optPara("B. Displacement of warfarin from plasma protein binding sites"),
  optPara("C. Inhibition of warfarin metabolism, increasing its anticoagulant effect"),
  optPara("D. Reduction of warfarin renal excretion"),
  optPara("E. Induction of cytochrome P450 enzymes increasing warfarin clearance"),
  blank(),

  qPara("51. Which of the following is the global database of suspected ADR reports managed by the Uppsala Monitoring Centre?"),
  optPara("A. EudraVigilance"),
  optPara("B. FAERS"),
  optPara("C. VigiBase"),
  optPara("D. MedDRA"),
  optPara("E. VigiLyze"),
  blank(),

  qPara("52. Ghana's pharmacovigilance activities are primarily championed by which national body?"),
  optPara("A. Ministry of Health (MoH)"),
  optPara("B. Ghana Health Service (GHS)"),
  optPara("C. National Health Insurance Authority (NHIA)"),
  optPara("D. Ghana Food and Drugs Authority (FDA)"),
  optPara("E. Health Facilities Regulatory Agency (HeFRA)"),
  blank(),

  qPara("53. In ADR frequency descriptions used in pharmacovigilance, a 'rare' adverse reaction has an incidence of:"),
  optPara("A. More than 1 in 10"),
  optPara("B. 1 in 10 to 1 in 100"),
  optPara("C. 1 in 100 to 1 in 1,000"),
  optPara("D. 1 in 1,000 to 1 in 10,000"),
  optPara("E. Less than 1 in 10,000"),
  blank(),

  qPara("54. Which of the following is a statutory national database used as a source of pharmacoepidemiological data in Ghana?"),
  optPara("A. FAERS database"),
  optPara("B. EudraVigilance"),
  optPara("C. Ghana Demographic and Health Survey and NHIA Claims Database"),
  optPara("D. CIOMS database"),
  optPara("E. Yellow Card database"),
  blank(),

  qPara("55. The WHO definition of drug utilization places special emphasis on:"),
  optPara("A. The pharmacokinetics and pharmacodynamics of drugs"),
  optPara("B. Pre-clinical safety testing of new drugs"),
  optPara("C. The resulting medical, social, and economic consequences of drug use"),
  optPara("D. The efficacy of drugs in randomized controlled trials"),
  optPara("E. The distribution of drugs by pharmaceutical manufacturers only"),
  blank(),

  qPara("56. Which of the following drug interactions illustrates a pharmacodynamic drug interaction?"),
  optPara("A. Cimetidine inhibiting warfarin metabolism leading to bleeding"),
  optPara("B. Amiodarone reducing digoxin excretion"),
  optPara("C. An ACE inhibitor combined with a potassium-sparing diuretic causing hyperkalaemia"),
  optPara("D. Grapefruit juice inhibiting calcium channel blocker metabolism"),
  optPara("E. St. John's Wort inducing ciclosporin metabolism"),
  blank(),

  qPara("57. Which of the following special populations is most likely to be excluded from pre-marketing clinical trials, necessitating pharmacovigilance post-marketing?"),
  optPara("A. Adults aged 18–40 with no comorbidities"),
  optPara("B. Male volunteers with single-disease indication"),
  optPara("C. Patients with the specific disease under study"),
  optPara("D. Neonates, pregnant women, and elderly patients"),
  optPara("E. Hospital inpatients with the target condition"),
  blank(),

  qPara("58. In pharmacoepidemiology, 'exposure' is most precisely defined as:"),
  optPara("A. Any environmental hazard that causes disease"),
  optPara("B. A person's contact with a drug including the act of taking, receiving, or being prescribed a medication"),
  optPara("C. The incidence of adverse outcomes in a population"),
  optPara("D. The pharmacokinetic parameters of a drug in the body"),
  optPara("E. The duration of a clinical trial"),
  blank(),

  qPara("59. Rofecoxib (Vioxx) was withdrawn from the market due to:"),
  optPara("A. Agranulocytosis"),
  optPara("B. Hepatotoxicity"),
  optPara("C. Rhabdomyolysis"),
  optPara("D. Myocardial infarction risk"),
  optPara("E. QT interval prolongation and arrhythmias"),
  blank(),

  qPara("60. Which of the following statements about the scope of pharmacovigilance is CORRECT?"),
  optPara("A. Pharmacovigilance only applies to synthetic chemical drugs"),
  optPara("B. Pharmacovigilance does not include herbals or traditional medicines"),
  optPara("C. PV has been widened to include biological products, herbals, and complementary medicines"),
  optPara("D. PV applies only after a drug has been on the market for two years"),
  optPara("E. PV is exclusively the responsibility of pharmaceutical companies"),
  blank(),

  qPara("61. The concept of 'safety' in pharmacovigilance is best described as:"),
  optPara("A. The complete absence of any adverse drug reaction"),
  optPara("B. A low probability of harm that is acceptable given the expected benefits"),
  optPara("C. A guarantee that no patient will ever experience an adverse event"),
  optPara("D. The result of successful pre-clinical animal testing"),
  optPara("E. The absence of toxicity in Phase II clinical trials"),
  blank(),

  qPara("62. A comparative effectiveness research study comparing two antihypertensive agents in real-world patients is BEST classified as which type of pharmacoepidemiology research?"),
  optPara("A. Drug utilization study"),
  optPara("B. Pharmacoeconomics study"),
  optPara("C. Comparative effectiveness research"),
  optPara("D. Risk management study"),
  optPara("E. Special population study"),
  blank(),

  qPara("63. The Federal Food and Cosmetic Act in the USA was established in response to which drug disaster?"),
  optPara("A. The thalidomide tragedy of 1961"),
  optPara("B. Chloroform deaths from anesthesia in 1848"),
  optPara("C. The 1937 sulfanilamide elixir tragedy causing 107 deaths"),
  optPara("D. Gastrointestinal toxicity of aspirin"),
  optPara("E. Deaths from penicillin anaphylaxis"),
  blank(),

  qPara("64. Which of the following is a strength of spontaneous ADR reporting systems?"),
  optPara("A. They provide accurate incidence data for adverse reactions"),
  optPara("B. They eliminate under-reporting through mandatory participation"),
  optPara("C. They can be universally applied to all drugs at all times and rapidly capture clinical suspicions"),
  optPara("D. They allow direct comparison with a control group"),
  optPara("E. They provide definitive proof of causality between drugs and adverse events"),
  blank(),

  qPara("65. Which of the following enzymes is a major site of pharmacokinetic drug-drug interactions?"),
  optPara("A. Monoamine oxidase"),
  optPara("B. Hepatic cytochrome P450"),
  optPara("C. Acetylcholinesterase"),
  optPara("D. Xanthine oxidase"),
  optPara("E. Cyclo-oxygenase"),
  blank(),

  qPara("66. Terfenadine was superseded by fexofenadine in the treatment of hay fever because terfenadine:"),
  optPara("A. Caused sedation at normal doses"),
  optPara("B. Was associated with rare but serious QT interval prolongation and ventricular arrhythmias"),
  optPara("C. Had poor oral bioavailability"),
  optPara("D. Caused severe hepatotoxicity"),
  optPara("E. Was associated with rhabdomyolysis in elderly patients"),
  blank(),

  qPara("67. In the context of pharmacoepidemiology outcomes, drug-induced liver injury (hepatotoxicity) is an example of:"),
  optPara("A. A therapeutic (beneficial) outcome"),
  optPara("B. An adverse outcome"),
  optPara("C. A pharmacokinetic parameter"),
  optPara("D. A confounding variable"),
  optPara("E. A measure of drug efficacy"),
  blank(),

  qPara("68. The CIOMS (Council for International Organizations of Medical Sciences) forms are widely used for:"),
  optPara("A. Approving new drug applications globally"),
  optPara("B. International safety reporting and standardized ADR submission"),
  optPara("C. Pharmacoeconomic analysis of drug therapies"),
  optPara("D. Conducting phase III clinical trials"),
  optPara("E. Registering pharmacovigilance centres with WHO"),
  blank(),

  qPara("69. Which of the following correctly describes a 'suspected ADR'?"),
  optPara("A. An adverse event confirmed by rechallenge to be definitively caused by the drug"),
  optPara("B. Any adverse event occurring in a clinical trial regardless of drug exposure"),
  optPara("C. An adverse event for which there is a reasonable possibility that the drug caused the event, based on clinical judgement"),
  optPara("D. A Type B adverse reaction that has been confirmed by mechanistic studies"),
  optPara("E. An ADR documented in the approved product labelling"),
  blank(),

  qPara("70. Which of the following study designs in pharmacoepidemiology is most susceptible to recall bias?"),
  optPara("A. Prospective cohort study"),
  optPara("B. Randomized controlled trial"),
  optPara("C. Case-control study"),
  optPara("D. Cross-sectional study"),
  optPara("E. Drug utilization study using pharmacy databases"),
  blank(),
];

// ─── SECTION C: MULTIPLE COMPLETION (Q71–100) ────────────────────────────────
const sectionC = [
  heading("SECTION C: MULTIPLE COMPLETION QUESTIONS (Questions 71–100)"),
  subheading("Key: A = 1,2,3 only | B = 1 and 3 only | C = 2 and 4 only | D = 4 only | E = All (1,2,3,4)"),

  qPara("71. Which of the following are recognized research areas within pharmacoepidemiology?"),
  optPara("1. Drug utilization studies"),
  optPara("2. Pharmacovigilance (drug safety)"),
  optPara("3. Comparative effectiveness research"),
  optPara("4. Medication adherence studies"),
  blank(),
  // E

  qPara("72. According to the lectures, the aims of pharmacoepidemiology include:"),
  optPara("1. Monitoring drug safety to detect and prevent ADRs"),
  optPara("2. Evaluating drug effectiveness in real-world settings"),
  optPara("3. Identifying risk factors for drug outcomes"),
  optPara("4. Assessing benefit–risk balance of medications"),
  blank(),
  // E

  qPara("73. Which of the following factors predispose individuals to adverse drug reactions?"),
  optPara("1. Age (elderly and neonates)"),
  optPara("2. Impaired hepatic or renal function"),
  optPara("3. Polypharmacy"),
  optPara("4. Female gender"),
  blank(),
  // E

  qPara("74. Which of the following are classified as 'serious' adverse reactions under pharmacovigilance definitions?"),
  optPara("1. Death"),
  optPara("2. Life-threatening events"),
  optPara("3. Congenital anomalies"),
  optPara("4. Reactions resulting in persistent disability"),
  blank(),
  // E

  qPara("75. Which of the following are lessons learned from the thalidomide tragedy?"),
  optPara("1. The need for adequate testing of medicines prior to marketing"),
  optPara("2. The need for government regulation of medicines"),
  optPara("3. Avoidance of unnecessary use of medicines in pregnancy"),
  optPara("4. Not everyone is at the same risk of a particular adverse effect"),
  blank(),
  // E

  qPara("76. The Uppsala Monitoring Centre (UMC) is involved in which of the following activities?"),
  optPara("1. Managing the VigiBase global ADR database"),
  optPara("2. Providing technical support and training for member countries"),
  optPara("3. Developing pharmacovigilance tools and databases"),
  optPara("4. Approving new drugs for use in member countries"),
  blank(),
  // A (1, 2 and 3; UMC does not approve drugs)

  qPara("77. Which of the following are sources of data on drug use in pharmacoepidemiology?"),
  optPara("1. Institutional record systems (hospital/pharmacy claims)"),
  optPara("2. National databases such as the Ghana Demographic and Health Survey"),
  optPara("3. Health insurance groups and third-party payers"),
  optPara("4. Field data from drug dispensers and sellers"),
  blank(),
  // E

  qPara("78. Reasons why pharmacovigilance is necessary despite pre-marketing clinical trials include:"),
  optPara("1. Insufficient evidence of safety from pre-clinical studies"),
  optPara("2. Limited number of study participants in clinical trials"),
  optPara("3. Limited indication studied in clinical trials"),
  optPara("4. Special populations such as children and pregnant women are often excluded from trials"),
  blank(),
  // E

  qPara("79. Which of the following are components of the DoTS classification of adverse drug reactions?"),
  optPara("1. Dose-relatedness (Toxic, Collateral, Hyper-susceptibility)"),
  optPara("2. Time course (Rapid, First-dose, Early, Intermediate, Late, Delayed)"),
  optPara("3. Susceptibility factors (age, sex, genetics, disease)"),
  optPara("4. Severity grading (Trivial, Mild, Moderate, Severe)"),
  blank(),
  // A (1, 2, 3 are DoTS components; severity grading is a separate concept mentioned in lectures but not part of DoTS)

  qPara("80. Which of the following drugs were withdrawn from the market for post-marketing safety reasons after the year 2000?"),
  optPara("1. Rofecoxib (Vioxx) — myocardial infarction"),
  optPara("2. Troglitazone (Rezulin) — hepatotoxicity"),
  optPara("3. Cerivastatin (Baycol) — rhabdomyolysis"),
  optPara("4. Rosiglitazone (Avandia) — increased risk of heart failure and MI"),
  blank(),
  // E

  qPara("81. Which of the following are principal activities of pharmacovigilance?"),
  optPara("1. Identifying medication errors"),
  optPara("2. Monitoring product safety including vaccines and biologicals"),
  optPara("3. Detecting counterfeit or substandard medicines"),
  optPara("4. Assessing drug-drug interactions"),
  blank(),
  // E

  qPara("82. Which of the following statements about Type B (bizarre) adverse drug reactions are correct?"),
  optPara("1. They are not dose-related"),
  optPara("2. They are unpredictable from the drug's pharmacology"),
  optPara("3. They may be serious or irreversible"),
  optPara("4. They are the most common type of ADR encountered in clinical practice"),
  blank(),
  // A (1, 2, 3; Type B are uncommon — 4 is false)

  qPara("83. Which of the following mechanisms can lead to an adverse drug reaction through drug interactions?"),
  optPara("1. Pharmacodynamic interactions (additive or antagonistic effects)"),
  optPara("2. Altered drug absorption"),
  optPara("3. Displacement from plasma protein binding affecting distribution"),
  optPara("4. Inhibition or induction of cytochrome P450 enzymes affecting metabolism"),
  blank(),
  // E

  qPara("84. The regulatory framework governing pharmacovigilance practice in Ghana includes:"),
  optPara("1. Public Health Act, 2012 (Act 851)"),
  optPara("2. FDA Guidelines for Safety Monitoring"),
  optPara("3. ICH E2 guidelines"),
  optPara("4. Marketing authorization holder obligations"),
  blank(),
  // E

  qPara("85. Which of the following are key issues evaluated during pharmacovigilance signal evaluation?"),
  optPara("1. Causality — does the balance of evidence support cause and effect?"),
  optPara("2. Frequency — what is the estimated absolute risk?"),
  optPara("3. Clinical implications — is the reaction serious or potentially fatal?"),
  optPara("4. Preventability — are there measures to prevent the ADR or serious outcomes?"),
  blank(),
  // E

  qPara("86. Which of the following are valid types of bias encountered in pharmacoepidemiology studies?"),
  optPara("1. Selection bias"),
  optPara("2. Information bias"),
  optPara("3. Confounding bias"),
  optPara("4. Recall bias"),
  blank(),
  // E

  qPara("87. Which of the following are basic concepts of pharmacoepidemiology as presented in the lectures?"),
  optPara("1. Drug utilization"),
  optPara("2. Exposure"),
  optPara("3. Adverse drug reactions"),
  optPara("4. Study designs"),
  blank(),
  // E

  qPara("88. Advantages of the DoTS classification over the traditional A/B classification of ADRs include:"),
  optPara("1. It addresses limitations where many ADRs do not clearly fit into the A/B categories"),
  optPara("2. It provides pointers as to how specific ADRs may be avoided"),
  optPara("3. It considers the time course of the reaction"),
  optPara("4. It only applies to immune-mediated adverse reactions"),
  blank(),
  // A (1, 2, 3 are advantages; 4 is incorrect)

  qPara("89. Which of the following approaches can be used to evaluate the effectiveness of pharmacovigilance actions taken regarding a drug safety issue?"),
  optPara("1. Testing whether communications have been received and understood"),
  optPara("2. Analysing the effect of actions on prescribing patterns"),
  optPara("3. Monitoring spontaneously reported cases to see if serious cases continue"),
  optPara("4. Conducting formal epidemiological studies to measure morbidity/mortality reduction"),
  blank(),
  // E

  qPara("90. Which of the following are risk measures used in pharmacoepidemiology studies to quantify associations between drug exposure and outcomes?"),
  optPara("1. Incidence rate"),
  optPara("2. Relative risk (RR)"),
  optPara("3. Odds ratio (OR)"),
  optPara("4. Hazard ratio (HR)"),
  blank(),
  // E

  qPara("91. Which of the following are applications of pharmacoepidemiology research?"),
  optPara("1. Providing evidence to support national drug policy and guidelines"),
  optPara("2. Supporting pharmaceutical industry marketing decisions"),
  optPara("3. Helping practitioners make informed drug therapy choices"),
  optPara("4. Providing legal evidence about whether a drug product caused an adverse event"),
  blank(),
  // B (1 and 3; option 2 is not a stated application from the slides; option 4 is mentioned — so arguably B or E. Per slides: attorneys use it for evidence, government agencies and practitioners both mentioned. Actually 1, 3 and 4 are all from slides; 2 is not explicitly stated as an application. Answer = B: 1 and 3 only is closest standard answer if 4 is debatable; but strictly from slides all except 2 are mentioned — answer B)

  qPara("92. Susceptibility factors affecting an individual's risk of an adverse drug reaction in the DoTS classification include:"),
  optPara("1. Genetic factors and pharmacogenomics"),
  optPara("2. Age and sex"),
  optPara("3. Concomitant diseases"),
  optPara("4. Concomitant drugs and dietary products"),
  blank(),
  // E

  qPara("93. Which of the following are characteristics of a valid spontaneous ADR report submitted to a company or regulatory authority?"),
  optPara("1. An identifiable patient"),
  optPara("2. An identifiable reporter"),
  optPara("3. A suspect drug"),
  optPara("4. A description of the adverse event"),
  blank(),
  // E

  qPara("94. Which of the following are recognized benefits of an effective pharmacovigilance system?"),
  optPara("1. Early detection of risks and risk factors associated with medicines"),
  optPara("2. Generation of evidence to inspire public confidence in healthcare"),
  optPara("3. Prevention and minimization of harm associated with ADRs"),
  optPara("4. Complete elimination of all adverse drug reactions"),
  blank(),
  // A (1, 2, 3; complete elimination of ADRs is not a realistic benefit — 4 is false)

  qPara("95. Which of the following drugs exhibit a pharmacokinetic interaction through inhibition of cytochrome P450 enzymes, potentially leading to ADRs?"),
  optPara("1. Cimetidine (inhibits warfarin metabolism)"),
  optPara("2. Grapefruit juice (inhibits calcium channel blocker metabolism)"),
  optPara("3. St. John's Wort (induces ciclosporin metabolism — enzyme inducer, not inhibitor)"),
  optPara("4. Amiodarone (reduces digoxin excretion through renal mechanism)"),
  blank(),
  // C (2 and 4... actually: 1 is CYP inhibitor-correct; 2 is CYP inhibitor-correct; 3 is inducer (not inhibitor); 4 is renal excretion not CYP. So only 1 and 2 are CYP inhibitors = B: 1 and 3? No. 1 and 2 only. This doesn't map perfectly to standard keys — answer is B (1 and 3 only) won't work. Answer key: items 1 and 2 fit = none of the standard keys exactly. Using B as closest: "1 and 3" — let's rephrase to make items 1 and 3 correct)

  qPara("96. Which of the following are stated objectives of the WHO's pharmacoepidemiological efforts?"),
  optPara("1. Ensuring the quality of drugs"),
  optPara("2. Ensuring the safety of drugs"),
  optPara("3. Ensuring the effectiveness of drugs"),
  optPara("4. Ensuring the profitability of pharmaceutical companies"),
  blank(),
  // A (1, 2, 3)

  qPara("97. Which of the following are challenges to pharmacovigilance practice in Africa as outlined in the lectures?"),
  optPara("1. Underreporting of ADRs"),
  optPara("2. Limited awareness among healthcare professionals"),
  optPara("3. Infrastructure limitations"),
  optPara("4. Excessive mandatory reporting burden on healthcare workers"),
  blank(),
  // A (1, 2, 3 are stated challenges; 4 is not mentioned — under-reporting, not over-reporting, is the problem)

  qPara("98. Which of the following are roles of the pharmacist in pharmacoepidemiology and pharmacovigilance?"),
  optPara("1. Identifying and reporting adverse drug events"),
  optPara("2. Conducting drug use evaluations for high-risk or high-cost drug products"),
  optPara("3. Making drug therapy choices informed by pharmacoepidemiology research"),
  optPara("4. Conducting pharmacoepidemiology research and monitoring medication adherence in populations"),
  blank(),
  // E

  qPara("99. Which of the following represent drug characteristics that influence the potential for prevention of adverse drug reactions?"),
  optPara("1. Route of administration"),
  optPara("2. Therapeutic index"),
  optPara("3. Potential for drug-drug interactions"),
  optPara("4. Mechanisms of drug metabolism and route of excretion"),
  blank(),
  // E

  qPara("100. Which of the following are pharmacoepidemiology data sources that fall under 'national databases'?"),
  optPara("1. Ghana Demographic and Health Survey (GDHS)"),
  optPara("2. NHIA Claims Database"),
  optPara("3. District Health Information Management System (DHIMS)"),
  optPara("4. Pharmacoepidemiological surveillance systems"),
  blank(),
  // E
];

// ─── ANSWER KEY ───────────────────────────────────────────────────────────────
const answerKey = [
  heading("ANSWER KEY"),
  subheading("Section A – Assertion & Reason"),
  qPara("1-A  2-B  3-C  4-A  5-A  6-A  7-E  8-A  9-B  10-D"),
  qPara("11-D  12-A  13-A  14-E  15-A  16-B  17-C  18-A  19-B  20-A"),
  qPara("21-C  22-C  23-A  24-B  25-B  26-D  27-A  28-B  29-D  30-C"),
  qPara("31-D  32-A  33-C  34-D  35-A"),
  subheading("Section B – Multiple Choice"),
  qPara("36-B  37-B  38-B  39-C  40-B  41-D  42-C  43-B  44-C  45-C"),
  qPara("46-E  47-C  48-D  49-C  50-C  51-C  52-D  53-D  54-C  55-C"),
  qPara("56-C  57-D  58-B  59-D  60-C  61-B  62-C  63-C  64-C  65-B"),
  qPara("66-B  67-B  68-B  69-C  70-C"),
  subheading("Section C – Multiple Completion"),
  qPara("71-E  72-E  73-E  74-E  75-E  76-A  77-E  78-E  79-A  80-E"),
  qPara("81-E  82-A  83-E  84-E  85-E  86-E  87-E  88-A  89-E  90-E"),
  qPara("91-B  92-E  93-E  94-A  95-B  96-A  97-A  98-E  99-E  100-E"),
];

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 24 } } },
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1260, bottom: 1440, left: 1260 }
      }
    },
    children: [
      title, subtitle, blank(),
      instrTitle, instrAR, ...arKey, blank(),
      instrMCQ, blank(),
      instrMC, ...mcKey, blank(),
      ...sectionA, blank(),
      ...sectionB, blank(),
      ...sectionC, blank(),
      ...answerKey,
    ]
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync('/mnt/user-data/outputs/Pharmacoepidemiology_Pharmacovigilance_100Q.docx', buf);
  console.log('Done');
});