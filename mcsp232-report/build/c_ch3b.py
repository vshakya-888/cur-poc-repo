DG = "/agent/repos/cur-poc-repo/mcsp232-report/diagrams/"


def run(d):
    d.h2("Intelligent Core: Procedural Design")
    d.p("This section specifies the algorithms of Modules 2, 4 and 5 in enough detail to be coded directly. Procedures are described in pseudo-code (a program design language) and flow charts, as recommended by IGNOU. Every number used in worked examples is **illustrative**; none is a measured result of the system.")

    # ---------------------------------------------------- 3.5.1
    d.h3("Resume parsing pipeline (NLP)")
    d.p("Module 2 converts an unstructured PDF or DOCX file into structured data in nine steps ({fig:nlp_pipeline}). The pipeline is a rule-based and statistical hybrid, following standard NLP practice {cite:jurafsky}: regular expressions and phrase matching for well-defined items, spaCy’s statistical models for named entities {cite:spacy}, and a controlled vocabulary (the skill master) for skills.")
    d.fig(DG + "nlp_pipeline.png", "nlp_pipeline", "Resume parsing and NLP processing pipeline", 15.0)
    d.tbl(["Step", "Design", "Notes and failure handling"], [
        ["1 Upload and validation", "Accept `.pdf` and `.docx` only. Verify the file signature: a PDF begins with `%PDF-`; a DOCX is a ZIP archive (`PK\\x03\\x04`) containing `word/document.xml`. Enforce the size limit from SYSTEM_CONFIG (initial value 5 MB, configurable). Store under a generated UUID file name outside the web root.", "Wrong type, signature or size → HTTP 400, nothing stored. Original file name is kept only as display text after escaping."],
        ["2 Text extraction", "PDF: pdfplumber `extract_text()` page by page {cite:pdfplumber}; if fewer than a threshold of characters result (initially 100), retry with PyMuPDF `get_text()` {cite:pymupdf}. DOCX: python-docx paragraphs and table cells in document order {cite:pydocx}.", "Still no text (for example a scanned image) → error “no extractable text; upload a text-based file”. OCR is out of scope."],
        ["3 Cleaning and normalisation", "Unicode NFKC normalisation {cite:unicode}; replace non-breaking spaces and control characters; map bullet glyphs to “- ”; re-join words hyphenated across line breaks when the next line starts in lower case; collapse repeated blanks while preserving line breaks.", "Line structure is kept because section headings are detected from lines."],
        ["4 Section segmentation", "A line is a heading if it has at most four words and, case-insensitively and ignoring a trailing colon, equals or starts with a known heading (education, qualifications, experience, work experience, employment, skills, technical skills, projects, certifications, summary, objective, achievements). Text up to the next heading belongs to the section.", "If no heading is found, the whole text is treated as one section; skills are still extracted from all text."],
        ["5 Entity extraction", "E-mail and phone by regular expressions. Name: first spaCy `PERSON` entity in the first 15 lines, else the first line of two to four capitalised words, else the account name. Education: degree patterns (B.Tech, B.E., BCA, MCA, M.Tech, M.Sc, MBA, Ph.D., Bachelor, Master, Diploma …) in the education section; the highest level found becomes `education_level`.", "Extracted contact data are shown to the candidate for confirmation and are not used in scoring."],
        ["6 Skill extraction", "A spaCy `PhraseMatcher` is built from every skill name and alias in the skill master {cite:spacy}. Matching runs on the lower-cased tokens and, in a second matcher, on lemmas so that plurals and inflections match. Aliases of two characters or fewer (for example “C”, “R”, “Go”) are matched case-sensitively and only inside the skills or projects section, to avoid false hits. Each match is mapped to its canonical `skill_id`; duplicates are removed.", "The candidate can remove a wrong skill or add a missing one from the master (FR-3.6). Terms that are frequent noun phrases in the skills section but absent from the master may be listed for the administrator (future enhancement)."],
        ["7 Experience computation", "See the experience algorithm below this table.", "Result is stored; it is not recomputed later, so the value does not depend on the date of viewing."],
        ["8 Embedding", "Build the scoring text (see Sec. 3.5.12), split it into windows, embed each window with the sentence-transformer, average the window vectors and normalise to unit length (Sec. 3.5.5).", "If the model is unavailable, the upload fails with a clear error and nothing is stored."],
        ["9 Persistence", "In one database transaction create the RESUME row and the RESUME_SKILL rows. If the transaction fails, delete the stored file.", "Atomic: no partial resume remains (NFR-10)."],
    ], [2.9, 8.6, 4.5], "parsesteps", "Design of the resume parsing steps", size=8.8)
    d.h4("Experience computation (step 7)")
    d.p("Total professional experience is the length of the **union** of the employment periods found in the experience section, so that overlapping jobs are not counted twice. Date expressions of the forms “Mon YYYY”, “MM/YYYY” and “YYYY”, joined by “–”, “-” or “to” and ending in a date or in “Present / Current / Till date”, are converted to month intervals. Year-only dates are read as whole calendar years (January of the start year to December of the end year); this convention can overstate experience by up to a year per entry and is recorded as a limitation. “Present” is replaced by the date of parsing. If no date range is found, a phrase such as “5 years of experience” is used as a fallback. The algorithm is:")
    d.code("""
FUNCTION compute_experience(experience_text, today)
    intervals = []
    FOR each date range (start, end) found in experience_text
        s = month_index(start); e = month_index(end OR today)
        IF e >= s THEN append (s, e) to intervals          # months since year 0
    END FOR
    SORT intervals by start
    merged = []
    FOR each (s, e) in intervals
        IF merged is empty OR s > merged.last.end + 1 THEN append (s, e)
        ELSE merged.last.end = max(merged.last.end, e)
    END FOR
    months = sum((e - s + 1) for (s, e) in merged)
    RETURN round(min(months / 12, MAX_YEARS), 1)             # MAX_YEARS = 50 sanity bound
END FUNCTION
""")
    d.p("**Top-level pseudo-code of Module 2:**")
    d.code("""
FUNCTION parse_resume(file, candidate, skill_master)
    validate(file)                                   # type, signature, size  -> raise ValidationError
    path  = store(file)                              # generated name, outside web root
    TRY
        text     = extract_text(path)                # pdfplumber -> PyMuPDF -> python-docx
        IF length(text) < MIN_CHARS THEN raise NoTextError
        text     = clean(text)
        sections = segment(text)
        contact  = extract_contact(text)             # e-mail, phone, name  (shown, not scored)
        edu      = extract_education(sections.education)
        years    = compute_experience(sections.experience OR text, today)
        skills   = match_skills(text, skill_master)  # set of skill_id
        scoring_text = strip_identity(text)          # Sec. 3.5.12
        vector   = embed_document(scoring_text)      # windows -> mean -> unit length
        BEGIN TRANSACTION
            resume = create Resume(candidate, path, scoring_text, vector, years)
            bulk-create ResumeSkill(resume, s) for s in skills
        COMMIT
        RETURN ParsedResume(contact, edu, years, skills, resume.id)
    CATCH any error
        delete file at path
        RAISE
    END TRY
END FUNCTION
""")

    # ---------------------------------------------------- 3.5.2
    d.h3("Text preprocessing for vectorisation")
    d.p("The two vectorisation methods need different preprocessing. **For TF-IDF** {cite:geron}, text is lower-cased, tokenised with a pattern that preserves technical tokens such as `c++`, `c#`, `.net` and `node.js`, stripped of English stop-words (NLTK list {cite:nltk}) and lemmatised (spaCy or WordNet lemmatiser); word bigrams are kept. **For sentence embeddings**, no stop-word removal or lemmatisation is applied, because transformer models are trained on natural text; only the cleaning of step 3 and the identity stripping of Sec. 3.5.12 are applied.")

    # ---------------------------------------------------- 3.5.3
    d.h3("TF-IDF vectorisation")
    d.p("In the vector-space model {cite:salton75, manning} a document is a vector of term weights. With raw term count tf(t, d) in document d, n documents in the corpus and document frequency df(t), the inverse document frequency in the smoothed form used by scikit-learn {cite:sklearndoc} is")
    d.eq("idf(t) = ln( (1 + n) / (1 + df(t)) ) + 1", label=True)
    d.p("and the weight of term t in document d is w(t, d) = tf(t, d) × idf(t); with the option `sublinear_tf`, tf is replaced by 1 + ln tf {cite:salton88}. The vector is divided by its Euclidean length, so that every document vector has unit length and the cosine similarity of two documents equals their dot product.")
    d.tbl(["Parameter", "Initial design value", "Reason"], [
        ["`ngram_range`", "(1, 2)", "Captures phrases such as “machine learning”."],
        ["`sublinear_tf`", "True", "Damps the effect of repeated terms."],
        ["`min_df` / `max_df`", "1 / 0.9 (to be tuned on the corpus)", "Remove terms found in almost every document."],
        ["`norm`", "l2", "Unit-length vectors."],
        ["`max_features`", "20,000", "Bounds memory."],
    ], [3.8, 5.0, 7.2], "tfidfpar", "Initial TF-IDF configuration (design values, to be tuned)", size=9.5)
    d.p("**Reproducibility.** idf depends on the corpus, so scores would drift whenever a document is added. To keep scores deterministic (NFR-9), the vectoriser is fitted on a **fixed reference corpus**, saved with its version identifier in the configuration, and re-fitted only by an explicit administrator action that is followed by recomputation of stored scores. TF-IDF is used as the baseline similarity backend and for evaluation; it is purely lexical and therefore cannot relate “neural networks” to “deep learning”.")

    # ---------------------------------------------------- 3.5.4
    d.h3("Sentence-embedding vectorisation")
    d.p("A sentence-embedding model maps a text to a dense vector in which semantically close texts are close in angle {cite:sbert}. Sentence-BERT obtains such vectors by pooling the token outputs of a BERT-type encoder {cite:bert} that has been trained with a siamese or contrastive objective. The design uses the distilled MiniLM encoder {cite:minilm} as released in `sentence-transformers/all-MiniLM-L6-v2` {cite:allminilm}, which produces **384-dimensional** vectors – the size fixed by the approved schema `VECTOR(384)` – and runs on a CPU. Embeddings are generated with normalisation enabled so that every stored vector has unit length. The model identifier is stored in SYSTEM_CONFIG; if another model is selected, it must also produce 384-dimensional vectors, and all stored vectors must be regenerated.")
    d.p("The suitability of all-MiniLM-L6-v2 for resume text is to be confirmed by comparing it with the TF-IDF baseline in the evaluation of Sec. 5.7; until then it is the selected candidate model.")

    # ---------------------------------------------------- 3.5.5
    d.h3("Long documents and vector storage")
    d.p("The model card states that input longer than 256 word pieces is truncated by default {cite:allminilm}. A two-page resume normally exceeds this, so using the default would silently ignore most of the content (risk R4). The design therefore embeds a document in **overlapping windows**:")
    d.nl([
        "split the scoring text into windows of 150 words with a stride of 100 words (an initial setting chosen so that a window stays below 256 word pieces; to be verified with the model’s tokenizer);",
        "embed each window to a unit vector e_{i};",
        "form the document vector as the normalised mean: e = (Σ e_{i}) / ‖Σ e_{i}‖.",
    ])
    d.p("Averaging yields the single vector per document that the `VECTOR(384)` column requires, but it blurs documents with several unrelated topics; this is a recognised limitation. A job description is embedded the same way, using the text “title. description. Required skills: skill names”. Vectors are stored as 32-bit floats; a 384-dimensional vector needs 1,544 bytes {cite:pgvector}.")

    # ---------------------------------------------------- 3.5.6
    d.h3("Cosine similarity")
    d.p("For vectors a and b the cosine similarity is")
    d.eq("cos(a, b) = (a · b) / (‖a‖ ‖b‖)", label=True)
    d.p("For unit-length vectors it reduces to the dot product a · b, which NumPy computes in O(d) with d = 384. Its theoretical range is [−1, 1]. TF-IDF vectors have non-negative components, so their cosine lies in [0, 1]. Sentence embeddings can, in principle, give a negative value for unrelated texts. To keep the composite score within 0–100, the semantic component is defined as")
    d.eq("S_{sem}(r, j) = max(0, cos(e_{r}, e_{j}))", label=True)
    d.p("pgvector’s `<=>` operator returns the cosine **distance** 1 − cos, so the similarity is recovered as 1 − distance {cite:pgvector}. The absolute value of a cosine similarity produced by an embedding model is not a probability and is not uniformly calibrated: what matters is the order it induces. This is why the weights are configurable and why scores are meant for ranking, not for absolute judgements.")

    # ---------------------------------------------------- 3.5.7
    d.h3("Weighted skill overlap")
    d.p("Let S_{j} be the set of canonical skills required by job j, each with an importance weight w_{j}(s) ∈ (0, 1] (table JOB_SKILL), and let S_{r} be the set of canonical skills found in resume r (table RESUME_SKILL). The weighted skill overlap is")
    d.eq("WSO(r, j) = ( Σ_{s ∈ S_{r} ∩ S_{j}} w_{j}(s) ) / ( Σ_{s ∈ S_{j}} w_{j}(s) )", label=True)
    d.p("It is the fraction of the **total required importance** that the candidate covers. Properties: (i) 0 ≤ WSO ≤ 1; (ii) WSO = 1 exactly when the candidate has every required skill, and 0 when he or she has none; (iii) multiplying all weights of a job by a constant leaves WSO unchanged, so recruiters need not make the weights add up to anything; (iv) skills that the candidate has but the job does not require neither raise nor lower the value (it is a weighted recall, not a precision); (v) the sum in the denominator is positive because an open job must have at least one required skill.")
    d.p("**Normalisation of skills.** Overlap is computed on canonical `skill_id`s, not on strings. Both the resume and the job are mapped through the skill master and its aliases, so “ML”, “machine-learning” and “Machine Learning” count as one skill (this addresses the “ML” example in Section 5.2 of the synopsis). The `proficiency` label is stored and displayed, but the baseline formula does not use it. **Limitations:** relations between skills (for example, that PyTorch implies deep learning) are not modelled; a skill that is missing from the master is invisible to the formula. A skill taxonomy such as ESCO or O*NET could extend the master in future {cite:esco, onet}, subject to their licence terms.")

    # ---------------------------------------------------- 3.5.8
    d.h3("Composite match score (approved formula)")
    d.p("The approved synopsis defines the match score of resume r for job j as follows; the formula is preserved unchanged:")
    d.eq("**Match Score(r, j) = 100 × ( w_{1} × cosine_similarity(resume, job) + w_{2} × weighted_skill_overlap )**,    w_{1} + w_{2} = 1", label=True)
    d.p("Instantiated with the components defined above, the score used by the system is")
    d.eq("MS(r, j) = round( 100 × ( w_{1} × S_{sem}(r, j) + w_{2} × WSO(r, j) ), 2 )", label=True)
    d.tbl(["Element", "Definition"], [
        ["Inputs", "Resume vector e_{r} and job vector e_{j} (unit length, 384-d); resume skill set S_{r}; job skills S_{j} with weights; weight w_{1} from SYSTEM_CONFIG (w_{2} = 1 − w_{1})."],
        ["Normalisation", "Both components lie in [0, 1] (S_{sem} after clipping at 0; WSO by construction). Because w_{1} + w_{2} = 1 and both weights are non-negative, the weighted sum is also in [0, 1] and the score is in [0, 100]. The result is rounded to two decimals for storage (`DECIMAL(5,2)`)."],
        ["Parameters", "w_{1} ∈ [0, 1] set by the administrator (Module 8). The initial value w_{1} = w_{2} = 0.5 is an **assumed, illustrative** value: it has not been calibrated or experimentally validated, and no evidence supports it. Sec. 5.7 describes how it could be calibrated. The similarity backend (embedding or TF-IDF) is also a configuration item."],
        ["Assumptions", "(A1) Text and required skills describe the job’s true requirements. (A2) The embedding captures task-relevant semantic similarity for resume text. (A3) The skill master covers the relevant skills. (A4) Required-skill weights reflect importance. (A5) The two components are comparable after both are scaled to [0, 1]. (A6) Resumes are text-based English documents."],
        ["Properties", "Bounded; deterministic; monotone in both components; **compensatory** (a high semantic similarity can offset missing skills); explainable (two components shown with matched and missing skills)."],
        ["Limitations", "(L1) The score is not a probability of suitability or of success. (L2) Cosine values from embeddings are model-dependent and not calibrated across models. (L3) A single weight pair is applied to all jobs. (L4) Compensation can rank a candidate lacking a critical skill above one who has it; the interface therefore shows missing skills prominently (a “must-have” flag is a future enhancement). (L5) Window-averaged embeddings can blur multi-topic resumes. (L6) Minimum experience is not in the formula and is shown only as a flag (FR-6.3). (L7) Parsing errors propagate into the score. (L8) The score can reflect biases present in the pre-trained model {cite:raghavan}."],
    ], [3.0, 13.0], "scoredef", "The match-score formula: inputs, normalisation, parameters, assumptions and limitations", size=9)
    d.h4("Worked example (illustrative values)")
    d.p("A job requires five skills with importance weights Python 0.9, Django 0.8, PostgreSQL 0.6, Machine Learning 0.7 and Docker 0.3 (total 3.3). Candidate A has Python, Django and PostgreSQL; Candidate B has Python, Machine Learning and Docker. The cosine similarities 0.72 (A) and 0.85 (B) are **assumed for illustration**; the system has not produced them.")
    d.tbl(["Quantity", "Candidate A", "Candidate B"], [
        ["Matched required skills", "Python, Django, PostgreSQL", "Python, Machine Learning, Docker"],
        ["Σ matched weights", "0.9 + 0.8 + 0.6 = 2.3", "0.9 + 0.7 + 0.3 = 1.9"],
        ["WSO = matched ÷ 3.3", "2.3 ÷ 3.3 = 0.6970", "1.9 ÷ 3.3 = 0.5758"],
        ["S_{sem} (assumed)", "0.72", "0.85"],
        ["MS with w_{1} = 0.3, w_{2} = 0.7", "100 × (0.216 + 0.4879) = 70.39", "100 × (0.255 + 0.4030) = 65.80"],
        ["MS with w_{1} = 0.5, w_{2} = 0.5", "100 × (0.360 + 0.3485) = 70.85", "100 × (0.425 + 0.2879) = 71.29"],
        ["MS with w_{1} = 0.7, w_{2} = 0.3", "100 × (0.504 + 0.2091) = 71.31", "100 × (0.595 + 0.1727) = 76.77"],
    ], [5.4, 5.3, 5.3], "worked", "Worked example of the match score with three weight settings (hand calculation, assumed cosine values)", size=9.3)
    d.p("The example shows why the weights matter: with w_{1} = 0.3 Candidate A ranks first, whereas with w_{1} = 0.5 and above Candidate B ranks first. The assumed 50:50 weights are therefore only a starting point; whether they are suitable can be established only by comparison with human judgements (Sec. 5.7).")

    # ---------------------------------------------------- 3.5.9
    d.h3("Matching workflow and ranking")
    d.p("{fig:matching_flow} shows the workflow executed by Process 4.0. The interchangeable similarity backends implement one interface, so the engine does not depend on whether TF-IDF or embeddings are used ({fig:class_services}).")
    d.fig(DG + "matching_flow.png", "matching_flow", "Matching engine workflow (Process 4.0)", 12.4)
    d.code("""
INTERFACE SimilarityBackend
    vectorise(text) -> vector            # unit length
    similarity(a, b) -> float in [0, 1]  # max(0, dot(a, b))

FUNCTION score_pair(resume R, job J, backend B, w1)
    w2   = 1 - w1
    sem  = B.similarity(R.vector, J.vector)
    need = J.skill_weights                       # dict {skill_id: weight}
    have = R.skill_ids                           # set of skill_id
    total = sum(need.values())
    wso  = sum(w for s, w in need.items() if s in have) / total
    ms   = round(100 * (w1 * sem + w2 * wso), 2)
    RETURN ms, sem, wso, matched = [s in need and s in have], missing = [s in need and s not in have]
END FUNCTION

FUNCTION rank_applicants(job J, k)
    rows = [score_pair(a.resume, J, backend, w1) for a in applications_of(J)]  # or read stored scores
    key  = (-score, -wso, applied_at, resume_id)       # deterministic tie-break
    RETURN the k smallest items by key                 # heap of size k: O(n log k)
END FUNCTION
""")
    d.p("**Ranking and tie-breaking.** Applicants are ordered by descending score. Equal scores are ordered by higher skill score, then earlier application time, then lower resume id, so that the same data always produce the same list (NFR-9). For the top-k list a bounded heap (`heapq.nlargest`) is used; for the full list a sort suffices. Stored scores are reused; they are recomputed only when a job, a resume or the weights change (FR-5.4).")

    # ---------------------------------------------------- 3.5.10
    d.h3("Job recommendation algorithm")
    d.p("Module 5 uses **content-based filtering** {cite:lops}: the candidate’s resume is the profile, each open job is an item, and the same score as in screening orders the items ({fig:recommend_flow}). Using one score for both purposes means that a job recommended to a candidate and the rank the same candidate would get from the recruiter are consistent.")
    d.fig(DG + "recommend_flow.png", "recommend_flow", "Job recommendation workflow (Process 5.0)", 12.4)
    d.code("""
FUNCTION recommend(candidate C, N, M)         # N: jobs returned, M: pre-filter size (initially 5*N)
    R = latest resume of C
    IF R is null THEN profile_text = C.headline + C.education_level; vector = embed(profile_text); skills = {}
    ELSE vector = R.embedding; skills = R.skill_ids
    candidates = open jobs WHERE job_id NOT IN (jobs applied by C)
    IF count(candidates) <= EXACT_LIMIT THEN pool = candidates                 # exact scan
    ELSE pool = M jobs of candidates with the smallest cosine distance to vector   # HNSW index; ef_search >= M
         IF count(pool) < N THEN pool = candidates                              # fall back to exact scan
    END IF
    scored = [score_pair((vector, skills), job, backend, w1) for job in pool]
    keep   = top N of scored by (score desc, wso desc, job_id asc) with score >= MIN_SCORE
    upsert RECOMMENDATION(C, job, score) for each kept job; delete older rows not in keep
    RETURN keep with matched / missing skills
END FUNCTION
""")
    d.p("The ANN pre-filter uses the HNSW graph index of pgvector {cite:hnsw, pgvector}. Because an approximate index applies filters after the graph search, the query asks for more neighbours than needed (M) and the search parameter `hnsw.ef_search` is set to at least M; if too few jobs survive the filters, the algorithm falls back to an exact scan. When no resume exists, the cold-start branch recommends from the profile text and states this to the user (FR-7.3). Recommendations are regenerated on demand and after the events of FR-7.5.")

    # ---------------------------------------------------- 3.5.11
    d.h3("Data structures and algorithm complexity")
    d.tbl(["Data structure", "Used for", "Reason"], [
        ["NumPy `float32` array of length 384", "Embeddings, window vectors", "Contiguous memory; fast dot product; matches pgvector storage."],
        ["`dict[int, float]` (skill_id → weight)", "Required skills of a job", "O(1) look-up while iterating over required skills."],
        ["`set[int]`", "Skill ids of a resume", "O(1) membership test for the overlap."],
        ["Trie-like phrase automaton (spaCy `PhraseMatcher`)", "Skill recognition", "Matches thousands of multi-word phrases in one pass over the tokens."],
        ["List of (start, end) month pairs", "Experience intervals", "Sorted once, merged in one pass (Sec. 3.5.1)."],
        ["Bounded min-heap (`heapq`)", "Top-k ranking", "O(n log k) instead of sorting all n."],
        ["Tuples as sort keys", "Deterministic ordering", "Lexicographic tie-breaks."],
        ["Module-level singleton", "Loaded models and the matcher", "Load once per worker process."],
    ], [5.2, 4.2, 6.6], "datastruct", "Data structures and their purpose", size=9.3)
    d.tbl(["Operation", "Time complexity", "Remarks"], [
        ["Text extraction", "O(L)", "L = characters of the document."],
        ["Skill matching", "O(T)", "T = tokens; automaton-based matching is linear in the text length for a fixed skill master."],
        ["Experience merge", "O(m log m)", "m = date ranges in a resume (small)."],
        ["Embedding of a document", "O(c · C_{enc})", "c ≈ L / stride windows; C_{enc} = cost of one encoder pass on ≤ 256 word pieces (constant)."],
        ["Cosine of two unit vectors", "O(d), d = 384", "A dot product."],
        ["Weighted skill overlap", "O(|S_{j}|)", "Hash look-ups."],
        ["Score of one pair", "O(d + |S_{j}|)", ""],
        ["Rank n applicants, top k", "O(n (d + |S_{j}|) + n log k)", "If stored scores are used: O(n log k) or an index scan."],
        ["Recommend, exact scan over m jobs", "O(m (d + |S_{j}|) + m log N)", "Adequate for small m."],
        ["Recommend with HNSW pre-filter", "O(log m) expected search + O(M (d + |S_{j}|))", "ANN search cost is empirical; recall is approximate {cite:hnsw}."],
        ["Space per document", "O(d) = 1.5 KB for the vector", "Plus text."],
    ], [5.2, 4.8, 6.0], "complex", "Algorithm complexity", size=9.3)

    # ---------------------------------------------------- 3.5.12
    d.h3("Fairness and privacy safeguards in the scoring text")
    d.p("Bias in hiring tools is a documented concern {cite:raghavan, dastin}. The design adopts the following measures; they **reduce** but do not eliminate risk, and their effect has not been measured.")
    d.bl([
        "**Blind scoring text.** Before embedding, the system removes the candidate’s name, e-mail addresses, phone numbers, URLs and lines that state date of birth, age, gender, marital status, nationality or photograph. The cleaned text is what is stored as `parsed_text` and what the models see.",
        "**No demographic features** are stored in the scoring tables or used in the formula.",
        "**Advisory use.** The recruiter sees the score, its two components and the matched / missing skills, and takes the decision. Status changes are audited.",
        "**Transparency.** The formula, weights and model identifier are documented and shown to administrators; candidates can see and correct their parsed skills.",
        "**Monitoring (planned).** The evaluation protocol of Sec. 5.7 includes a sanity check of score differences across resume variants that differ only in identity terms; a systematic fairness audit is a future enhancement (Sec. 8.2).",
    ])
