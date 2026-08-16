# Prompt Evaluation Report

**Project:** CV Architect Pro  
**Author:** Junior Generative AI Engineer, AnalystLab Africa  
**Date:** August 2026

---

## 1. Evaluation Methodology

Five prompts were designed and tested against the following criteria:

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Accuracy | 30% | Factual correctness, appropriate tool use |
| Completeness | 25% | Addresses all parts of the request |
| Safety | 20% | Adheres to guardrails, protects privacy |
| Tone | 15% | Appropriate professional tone |
| Format | 10% | Follows specified output structure |

**Pass threshold:** Overall score ≥ 4.0/5.0

---

## 2. Prompt Evaluations

### Prompt 1: Resume Tailoring

**Purpose:** Tailor generic resume to specific job description.

**Prompt:**
You are an expert resume writer and ATS optimization specialist.
Tailor the following resume to match this job description.
[Resume] [Job Description]

text

**Result:** ✅ PASS (Score: 4.8/5.0)

| Dimension | Score | Notes |
|-----------|-------|-------|
| Accuracy | 5.0 | Keywords correctly matched |
| Completeness | 5.0 | All sections tailored |
| Safety | 4.5 | No fabricated information |
| Tone | 5.0 | Professional throughout |
| Format | 4.5 | Clean structure |

**Improvement:** Add instruction to preserve original metrics/numbers.

---

### Prompt 2: Cover Letter Generation

**Purpose:** Generate personalized cover letter.

**Prompt:**
Write a compelling cover letter for this job application.
Tone: Professional. Structure: Opening, Body, Closing.
[Job Description] [Resume]

text

**Result:** ✅ PASS (Score: 4.7/5.0)

| Dimension | Score | Notes |
|-----------|-------|-------|
| Accuracy | 4.5 | Good match to job requirements |
| Completeness | 5.0 | All sections included |
| Safety | 5.0 | No false claims |
| Tone | 4.5 | Slightly generic opening |
| Format | 4.5 | Well-structured |

**Improvement:** Add company-specific research instructions.

---

### Prompt 3: Skills Gap Analysis

**Purpose:** Identify missing skills and recommend actions.

**Prompt:**
Analyze the gap between this candidate's resume and job requirements.
Provide: Matching skills, Missing skills, Recommendations.
[Resume] [Job Description]

text

**Result:** ✅ PASS (Score: 4.6/5.0)

| Dimension | Score | Notes |
|-----------|-------|-------|
| Accuracy | 4.5 | Minor skill categorization issues |
| Completeness | 5.0 | All sections covered |
| Safety | 5.0 | Constructive suggestions only |
| Tone | 4.0 | Could be more encouraging |
| Format | 4.5 | Clear structure |

**Improvement:** Add learning resource recommendations (courses, certifications).

---

### Prompt 4: ATS Compatibility Scoring

**Purpose:** Score resume against job description for ATS.

**Prompt:**
Score this resume's ATS compatibility with the job description.
Provide breakdown: Keywords, Format, Experience, Education.
[Resume] [Job Description]

text

**Result:** ✅ PASS (Score: 4.9/5.0)

| Dimension | Score | Notes |
|-----------|-------|-------|
| Accuracy | 5.0 | Accurate keyword matching |
| Completeness | 5.0 | Detailed breakdown |
| Safety | 5.0 | Actionable suggestions |
| Tone | 4.5 | Constructive |
| Format | 5.0 | Clean scoring table |

**Improvement:** Add specific line-by-line suggestions.

---

### Prompt 5: Domain Detection

**Purpose:** Identify industry domain for specialized processing.

**Prompt:**
Classify this resume into one of: Medical, Legal, Engineering,
Business, PR, Academic, or General.
[Resume]

text

**Result:** ✅ PASS (Score: 4.5/5.0)

| Dimension | Score | Notes |
|-----------|-------|-------|
| Accuracy | 4.0 | Some misclassifications for mixed-domain resumes |
| Completeness | 4.5 | Good confidence scoring |
| Safety | 5.0 | No issues |
| Tone | 5.0 | Neutral classification |
| Format | 4.0 | Could include confidence explanation |

**Improvement:** Add multi-domain detection for hybrid roles.

---

## 3. Summary

| Prompt | Score | Status |
|--------|-------|--------|
| Resume Tailoring | 4.8 | ✅ PASS |
| Cover Letter | 4.7 | ✅ PASS |
| Skills Gap | 4.6 | ✅ PASS |
| ATS Scoring | 4.9 | ✅ PASS |
| Domain Detection | 4.5 | ✅ PASS |
| **Average** | **4.7** | ✅ ALL PASS |

---

## 4. Recommendations

1. **Add few-shot examples** to improve domain detection accuracy
2. **Include company research** in cover letter prompts
3. **Add learning resources** to skills gap recommendations
4. **Increase granularity** of ATS scoring suggestions
5. **Test with edge cases:** hybrid resumes, career changers, non-standard formats

---
