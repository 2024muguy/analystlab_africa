# Problem Definition Report

**Project:** CV Architect Pro — AI-Powered Resume & Cover Letter Assistant  
**Author:** Junior Generative AI Engineer, AnalystLab Africa  
**Date:** August 2026  
**Week:** 2 Assignment

---

## 1. Business Problem

Job seekers spend hours manually tailoring resumes and cover letters for each job application. This manual process leads to:

- **Generic applications** that fail Applicant Tracking System (ATS) filters
- **Inconsistent quality** across different job applications
- **Missed keywords** from job descriptions that would improve matching
- **Time wasted** on repetitive formatting and rewriting
- **Lack of domain expertise** when applying to unfamiliar industries

**Core Problem Statement:**  
*Job seekers need an intelligent, automated system that tailors their resume and cover letter to specific job descriptions using industry-specific expertise, while maintaining ATS compatibility and professional quality.*

---

## 2. Target Users

### Primary Users
| User Type | Needs | Pain Points |
|-----------|-------|-------------|
| Job seekers (all levels) | Tailored resumes, cover letters, ATS optimization | Time, expertise gap, formatting |
| Career changers | Transferable skill highlighting | Domain unfamiliarity |
| Recent graduates | First resume creation | Lack of experience knowledge |

### Secondary Users
| User Type | Needs |
|-----------|-------|
| Career counselors | Tools to assist multiple clients |
| HR professionals | Resume quality benchmarks |
| Recruiters | Better candidate matching |

---

## 3. Proposed AI Solution

**CV Architect Pro** is a multi-agent AI platform that:

1. **Accepts multiple input formats:** PDF upload, text paste, LinkedIn import
2. **Detects industry domain** using keyword analysis (7 domains supported)
3. **Routes to domain-specialized AI agents** (Medical, Legal, Engineering, Business, PR, Academic, General)
4. **Optimizes resume content** with domain-specific keywords, action verbs, and formatting
5. **Scores ATS compatibility** against target job descriptions
6. **Generates tailored cover letters** with tone customization
7. **Provides human-in-the-loop review** for final editing
8. **Exports in multiple formats:** PDF, DOCX, LaTeX, TXT, HTML, JSON, Markdown

### Architecture Overview
User Input → Document Ingestion → Information Extraction → Domain Classification
→ Content Optimization (Swarm Agents) → ATS Scoring → Template Formatting
→ Human Review (HITL) → Final Export

 
---

## 4. Expected Benefits

| Benefit | Metric | Target |
|---------|--------|--------|
| Time savings | Hours per application | 90% reduction |
| ATS compatibility | Score | 70%+ |
| Domain relevance | Keyword match rate | 80%+ |
| User satisfaction | CSAT | 4.5/5 |
| Cost savings | Per application | ~$50 (vs professional writer) |

---

## 5. Potential Challenges

| Challenge | Impact | Mitigation |
|-----------|--------|------------|
| LLM hallucination | Incorrect resume content | MCP tool grounding, confidence thresholds |
| Domain accuracy | Wrong agent selection | Swarm detection, fallback to General |
| ATS compatibility | Format rejection | Template validation, plain-text option |
| API rate limits | Slow generation | Caching, batch processing |
| Data privacy | Resume data exposure | Encryption, no persistent storage |
| Bias in AI suggestions | Unfair recommendations | Diverse training data, human review |
| User trust | Adoption reluctance | Transparency, HITL control |

---

## 6. Success Metrics

| KPI | Definition | Target |
|-----|-----------|--------|
| Deflection Rate | % resolved without human intervention | >60% |
| ATS Score | Average compatibility score | >75% |
| Domain Accuracy | Correct agent routing | >85% |
| Generation Speed | Time per resume | <30 seconds |
| User Satisfaction | Post-generation survey | >4.2/5 |

---

## 7. Scope

### In Scope (MVP)
- Resume text input (paste)
- Job description input
- Domain auto-detection
- Basic resume optimization
- Cover letter generation
- ATS score display
- Text and Markdown export

### Out of Scope (Future)
- LinkedIn API integration
- Real-time collaborative editing
- Multi-user accounts
- Mobile app

---

## 8. Conclusion

CV Architect Pro addresses a clear market need by combining multi-agent AI expertise with practical resume optimization tools. The phased approach allows for rapid validation while building toward a comprehensive platform.

---
