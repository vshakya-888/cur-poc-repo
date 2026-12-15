# MCSP-232 project report - Intelligent Resume Screening and Job Recommendation System

Design-phase report for the IGNOU MCA_NEW project (MCSP-232), prepared from the approved synopsis and the official
IGNOU *Project Guidelines for MCA_NEW (MCSP-232)*.

**Status:** the report documents analysis and design in full. The application is **not implemented and not tested**;
the report contains no screenshots, test results or measurements, and all personal details, signatures and approvals
are marked placeholders (yellow). See the companion documents for what remains.

## Deliverables (`output/`)

| File | Content |
|---|---|
| `MCSP232_Project_Report_...System.docx` | Complete editable report (Word) |
| `MCSP232_Project_Report_...System.pdf` | Same report as PDF (rendered from the DOCX) |
| `MCSP232_Revision_Corrections.docx/.pdf` | Concise list of the substantive corrections made in the revision |
| `MCSP232_Guide_Confirmation_Items.docx/.pdf` | Specific points that need the project guide's confirmation |
| `MCSP232_IGNOU_Compliance_Checklist.docx/.pdf` | Final compliance checklist (requirement, section/page, status) |
| `MCSP232_Diagrams_Pack.pdf`, `MCSP232_Diagrams_PNG.zip` | All 30 figures, one per page / as PNG files |

## Rebuilding

```bash
pip install python-docx matplotlib reportlab pymupdf pillow lxml
sudo apt install libreoffice-writer graphviz      # soffice is used for DOCX -> PDF
cd build
python3 fig_dfd.py && python3 fig_struct.py && python3 fig_er.py && python3 fig_behav.py && python3 fig_class.py && python3 fig_ui.py
python3 build.py              # report (iterates until page numbers are stable)
python3 build_diagrams_pack.py
python3 build_review_docs.py
python3 verify.py && python3 verify2.py && python3 verify_fidelity.py && python3 ooxml_check.py ../output/*.docx
```

`build/c_*.py` hold the chapter text, `build/snippets/` the reference code and SQL printed in Chapter 4,
`diagrams/` the generated figures.


## Submission copy

`output_submission/` holds the report with the supplied signed originals inserted (proforma, approval letter, guide CV, Certificate of Originality). Contact details and addresses are blacked out and the guide's identity proof is left as a marked page, because this repository is public. Insert the identity proof (and, if preferred, the unredacted originals) in Word before printing.
