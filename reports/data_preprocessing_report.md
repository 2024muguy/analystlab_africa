# Data Preprocessing Report

**Project:** CV Architect Pro  
**Author:** Junior Generative AI Engineer, AnalystLab Africa  
**Date:** August 2026

---

## 1. Business Objective

The goal of this preprocessing pipeline is to prepare domain-specific resume datasets for fine-tuning specialized AI agents. The datasets cover seven industry domains: Medical, Legal, Engineering, Business, Public Relations, Academic, and General.

**Success Criteria:**
- 95%+ data completeness after cleaning
- Zero duplicate records
- All features properly encoded and scaled
- Outliers identified and treated
- Processed datasets ready for model training

---

## 2. Data Quality Issues Identified

| Issue Type | Severity | Domains Affected | Description |
|------------|----------|-----------------|-------------|
| Missing values | Medium | All | Empty fields in skills, experience, and contact info |
| Duplicate records | Low | Medical, Business | Repeated resume entries from same candidate |
| Inconsistent data types | Medium | Engineering | Mixed string/numeric for experience years |
| Outliers | Low | Business | Extreme salary/experience values |
| Text noise | High | All | Special characters, extra whitespace, inconsistent formatting |

---

## 3. Preprocessing Decisions

### 3.1 Missing Value Treatment

| Column | Strategy | Rationale |
|--------|----------|-----------|
| `experience_years` | Median imputation | Robust to outliers, preserves distribution |
| `education_level` | Mode imputation | Most common value is reasonable default |
| `skills_count` | Median imputation | Similar to experience years |
| `has_linkedin` | Fill False | Conservative default (assume not present) |
| `score` | Median imputation | Neutral score preserves ranking |

### 3.2 Duplicate Removal

- **Exact duplicates:** Removed using `drop_duplicates()`
- **Near-duplicates:** Removed based on `resume_text` column similarity

### 3.3 Data Type Validation

| Column | Original Type | Corrected Type |
|--------|--------------|----------------|
| `experience_years` | String (sometimes) | Integer |
| `skills_count` | Float | Integer |
| `has_summary` | String "true"/"false" | Boolean |
| `education_level` | String | Category |

### 3.4 Feature Encoding

- **Label Encoding:** `education_level`, `experience_level`, `resume_length_category`
- **One-Hot Encoding:** `industry` (nominal category)

### 3.5 Feature Scaling

- **StandardScaler** applied to: `experience_years`, `skills_count`, `certifications_count`, `resume_length_chars`

### 3.6 Outlier Detection

- **Method:** IQR (Interquartile Range)
- **Threshold:** 1.5 × IQR
- **Treatment:** Capping to upper/lower bounds

---

## 4. Feature Engineering Techniques

| New Feature | Formula | Purpose |
|-------------|---------|---------|
| `experience_level` | Bin experience years into Entry/Junior/Mid/Senior/Executive | Categorical analysis |
| `skills_density` | skills_count ÷ (resume_length_chars/1000) | Normalize skills by resume length |
| `cert_per_year` | certifications_count ÷ experience_years | Certification rate |
| `completeness_score` | % of optional fields present | Resume quality metric |
| `keyword_richness` | unique_words ÷ total_words × 100 | Vocabulary diversity |

---

## 5. Key Observations

1. **Domain differences:** Engineering resumes average 40% more skills than Medical resumes
2. **Experience distribution:** Business domain has highest variance in experience years
3. **Missing data:** LinkedIn presence is the most commonly missing field (30% of all resumes)
4. **Outliers:** 5% of Business resumes had experience years > 30 (likely data entry errors)
5. **Text quality:** 15% of resumes required significant text cleaning

---

## 6. Visualizations Created

| # | Chart Type | Description |
|---|-----------|-------------|
| 1 | Histogram | Experience years distribution by domain |
| 2 | Box Plot | Skills count by domain |
| 3 | Correlation Heatmap | Feature correlations |
| 4 | Count Plot | Education level by domain |
| 5 | Scatter Plot | Experience vs Score |
| 6 | Pair Plot | Multi-feature relationships |

---

## 7. Output Files

Processed datasets saved to `data/processed/`:
- `medical_processed.csv`
- `legal_processed.csv`
- `engineering_processed.csv`
- `business_processed.csv`
- `pr_processed.csv`
- `academic_processed.csv`

---

## 8. Next Steps

1. Use processed datasets for domain model fine-tuning (Notebook 2)
2. Train ATS scoring model on processed features (Notebook 3)
3. Run visualization and analysis (Notebook 4)
4. Validate model performance against test set

---
