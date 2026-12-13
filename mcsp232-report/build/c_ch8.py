def run(d):
    d.chapter("Limitations, Future Scope and Conclusion")
    d.status("Complete", "Not applicable", "Not applicable")

    d.h2("Limitations")
    d.p("The limitations below concern the design as it stands and the state of the work. They are stated so that the results of the future implementation and evaluation can be interpreted correctly.")
    d.tbl(["Area", "Limitation", "Consequence / mitigation"], [
        ["Project status", "The application is not implemented and not tested; the design has been validated only by review and, for the SQL scripts, by execution on an empty database.", "No claim about functionality, speed or accuracy can be made yet. Chapter 5 defines how to obtain the evidence."],
        ["Document formats", "Only text-based PDF and DOCX; no OCR for scanned resumes; layouts such as multiple columns and text boxes may be extracted in the wrong order.", "The candidate reviews and corrects the parsed skills; image-only files are rejected with advice."],
        ["Language", "English only.", "Multilingual support is a future enhancement."],
        ["Parsing", "Rule-based segmentation and phrase matching depend on conventional headings and on the skill master’s coverage; year-only dates can overstate experience by up to a year per entry; very short aliases are restricted to avoid false hits.", "Editable parsed data; administrator keeps the master and aliases up to date."],
        ["Embeddings", "A general-purpose pre-trained model is used without domain adaptation; long documents are handled by averaging window vectors, which can blur distinct topics; the model’s similarity values are not calibrated.", "Weights configurable; evaluation against a TF-IDF baseline; option to change the model (same dimension)."],
        ["Score formula", "Compensatory: a high semantic score can offset a missing critical skill; one global weight pair for all jobs; skill relations and proficiency are not modelled; minimum experience is shown but not scored.", "Missing skills are displayed prominently; “must-have” skills and per-job weights are future enhancements."],
        ["Evaluation", "No ground truth exists in advance; planned datasets are small and partly synthetic; rater judgement is subjective.", "Report agreement, sample sizes and confidence intervals; avoid over-claiming."],
        ["Fairness", "Removing identity terms does not remove all proxies for protected attributes, and the pre-trained model may encode social bias {cite:raghavan}.", "Advisory use only; audit trail; systematic bias audit is a future enhancement."],
        ["Security", "No multi-factor authentication, e-mail verification, antivirus scanning of uploads or formal penetration test.", "Documented controls (Chapter 6); listed as future work."],
        ["Scalability", "A single application server; parsing is synchronous inside the request.", "Adequate for the project scale; a task queue and caching are future work."],
        ["Scope", "Interview scheduling, offers, payments and a native mobile app are excluded (synopsis).", "See Sec. 8.2."],
    ], [2.4, 7.4, 6.2], "limits", "Limitations", size=9)

    d.h2("Future Scope and Further Enhancement")
    d.p("The first six items are those of Section 12 of the approved synopsis; the others are additional possibilities identified during design.")
    d.tbl(["No.", "Enhancement", "Benefit", "Notes"], [
        ["F1", "LLM-based resume summarisation and natural-language “why this candidate matched” explanations (synopsis)", "Better explanations for recruiters", "Must keep personal data under control; evaluate hallucination risk."],
        ["F2", "Bias detection and fairness checks (synopsis)", "More equitable screening", "Selection-rate comparison across groups; counterfactual tests."],
        ["F3", "Interview scheduling and e-mail / notification integration (synopsis)", "Complete hiring workflow", "Requires mail server or provider."],
        ["F4", "Collaborative filtering and learning-to-rank from recruiter shortlisting behaviour (synopsis)", "Recommendations that learn from outcomes", "Needs enough interaction data; risk of reinforcing past bias."],
        ["F5", "Multilingual resume parsing for regional languages (synopsis)", "Wider user base", "Multilingual embedding model; language-specific parsing rules."],
        ["F6", "Native mobile application and richer analytics (synopsis)", "Convenience; insight", "REST API is already available."],
        ["F7", "OCR for scanned resumes", "Accept image-only documents", "Adds an OCR dependency and error source."],
        ["F8", "Skill taxonomy / ontology (for example ESCO or O*NET) with skill inference and related-skill credit", "Richer skill matching than exact canonical match", "Check licences {cite:esco, onet}."],
        ["F9", "Must-have and nice-to-have skill classes; per-job weights; calibrated scores", "Reduces compensatory effect", "Changes the formula; needs guide approval."],
        ["F10", "Fine-tuning the embedding model on domain resume–job pairs", "Higher relevance", "Needs labelled data; reproducibility controls."],
        ["F11", "Background task queue and caching for parsing and recomputation", "Responsiveness and scalability", "Adds infrastructure (message broker)."],
        ["F12", "Multi-factor authentication, e-mail verification, malware scanning", "Stronger security", ""],
        ["F13", "Containerisation, continuous integration and automated deployment", "Repeatable builds", ""],
        ["F14", "Scheduled data-retention purge and consent management console", "Privacy compliance", "Links to Sec. 6.7."],
    ], [1.0, 6.2, 4.0, 4.8], "future", "Future scope and enhancements", size=9)

    d.h2("Conclusion")
    d.p("This report has documented the analysis and design of the **Intelligent Resume Screening and Job Recommendation System**, a role-based web application that parses resumes with NLP, scores candidate–job pairs with the approved composite formula, ranks applicants for recruiters, recommends jobs to candidates, tracks applications, and supports administration and reporting. Starting from the approved synopsis and the IGNOU guidelines, it has (i) established the need and the feasibility of the project; (ii) planned it with a function-point estimate, a Gantt chart, a PERT/CPM network and a risk register; (iii) specified it in an IEEE-style SRS; (iv) modelled it with DFDs of three levels, use-case, activity, sequence, state and class diagrams and an ER model with a data dictionary; (v) designed a normalised database with explicit integrity rules, the NLP pipeline, the TF-IDF and sentence-embedding methodology, the weighted skill-overlap measure, the match-score and recommendation algorithms with complexity analysis, the user interface and the REST API; (vi) designed security measures including role-based access control; and (vii) prepared a complete test design and an evaluation protocol for match quality.")
    d.p("A significant part of the engineering value of the design lies in its transparency. The approved formula is kept unchanged, and its inputs, normalisation, assumptions and limitations are stated openly (Sec. 3.5.8). The worked example shows that the ranking of two candidates can change with the weights, which is why the weights are administrator-configurable and why an evaluation against human judgements is planned rather than assumed.")
    d.callout("pend", "WHAT THIS CONCLUSION CANNOT YET STATE.", "Whether the implemented system parses accurately, ranks usefully and performs within the proposed targets is unknown, because the application has not been built or tested. A final conclusion about the effectiveness of the system, the achievement of objectives O1–O9 and the lessons of development can be written only after implementation and the tests of Chapter 5. [[STUDENT TO WRITE THE FINAL CONCLUSION FROM ACTUAL RESULTS]].")
    d.h3("Roadmap to completion")
    d.tbl(["Step", "Activity (PERT)", "Output required for the final report", "Report sections to update"], [
        ["1", "C – environment and database", "Working repository, migrations, skill-master seed", "Ch. 4 status register"],
        ["2", "D – Modules 1, 2, 3 (and skill master)", "Source code, unit tests, parsed examples, screenshots S02–S08, S13, S14", "Ch. 4, 5, 7; status tags"],
        ["3", "E – Module 4", "Source code, unit tests, first evaluation run (Sec. 5.7), choice of w_{1}", "Ch. 3.5 (decisions), 4, 5"],
        ["4", "F, G – Modules 5, 6, 7, 8", "Source code, tests, screenshots, sample reports", "Ch. 4, 5, 7"],
        ["5", "H – integration and system testing", "Executed test tables with actual results, defect log, performance measurements, debugging record", "Ch. 5 (all tables), 8.1"],
        ["6", "I – documentation", "Final conclusion, complete source listing, CD, signed certificate, declaration, bio-data, proforma; page-count check (100–125 pages excluding code)", "Front matter, Ch. 4, 8.3"],
    ], [1.0, 4.0, 7.2, 3.8], "roadmap", "Roadmap from design report to final report", size=9)
