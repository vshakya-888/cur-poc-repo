def run(d):
    d.chapter("Limitations, Future Scope and Conclusion")

    d.h2("Limitations")
    d.p("The limitations below concern the design as it stands and the extent to which it has been verified. They are stated so that later implementation and evaluation results can be interpreted correctly.")
    d.tbl(["Area", "Limitation", "Consequence / mitigation"], [
        ["Extent of verification", "The design has been verified by review, by executing the database scripts and by running the scoring and experience modules on sample inputs (Sec. 1.9). The application as a whole, its performance and the quality of its match scores have not been evaluated.", "No claim about the speed or accuracy of the system is made; Chapter 5 defines the tests and the evaluation protocol by which these will be established."],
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
    d.p("The conclusions that this report supports are conclusions about the design: that the approved objectives can be met by the specified architecture; that the data model is consistent and normalised; that the matching formula is well defined, bounded and explainable; and that the work can be verified by the specified tests. Conclusions about the behaviour of the running system – the accuracy of parsing, the usefulness of the ranking, performance under load and user acceptance – depend on implementation and on executing the tests and evaluation protocol of Chapter 5, and are outside what this report establishes.")
    d.p("The next steps are the implementation of the eight modules in the four increments of Sec. 2.4, the execution of the test specification, the evaluation of match quality against human judgement (Sec. 5.7) with calibration of the weight w_{1}, and capture of the user interface for documentation.")
