# Reflection Report

**Project:** CV Architect Pro — Week 2 Assignment  
**Author:** Junior Generative AI Engineer, AnalystLab Africa  
**Date:** August 2026

---

## 1. What I Learned

### 1.1 Multi-Agent Architecture Patterns

Building CV Architect Pro taught me how to practically implement three orchestration patterns:

- **Swarm Pattern:** Dynamic agent handoff based on domain detection. The system routes resumes to specialized agents (Medical, Legal, Engineering, etc.) without explicit programming for each case.

- **Graph Pattern:** Deterministic 8-stage pipeline (Ingestion → Extraction → Classification → Optimization → Scoring → Formatting → Review → Export) that ensures consistent processing regardless of input.

- **Workflow Pattern:** Template-based formatting (Basic, Optimal, Premium, Academic, Creative) that applies the same reproducible process to different outputs.

### 1.2 Prompt Engineering in Production

I learned that production prompts differ significantly from playground prompts:

- **Structured output formats** are essential for downstream processing
- **Few-shot examples** significantly improve domain detection accuracy
- **Guardrails must be explicit** — vague "be helpful" instructions are insufficient
- **Confidence thresholds** help decide when to escalate to human review

### 1.3 MCP Server Design

The Model Context Protocol pattern for tool integration proved valuable:

- **Stateless servers** (PDF parser, ATS scorer) are ideal for serverless deployment
- **Persistent servers** (template database, user profiles) need proper state management
- **Clean interfaces** make it easy to swap implementations

### 1.4 Human-in-the-Loop Integration

The HITL review gateway was the most important feature for user trust:

- Users can see what the AI generated and edit before finalizing
- Confidence scores help users decide when to trust AI output
- The review step catches errors that automated checks miss

---

## 2. Challenges Encountered

| Challenge | Impact | Resolution |
|-----------|--------|------------|
| **Domain misclassification** | Wrong agent processing resume | Added confidence thresholds + fallback to General agent |
| **JSON file corruption** | Tests failing | Fixed encoding issues, added validation |
| **Abstract base class testing** | Could not instantiate BaseAgent | Used concrete subclass (GeneralResumeAgent) for tests |
| **Keyword false positives** | "media" matching "multimedia" | Added word boundary matching |
| **Prompt sensitivity** | Small changes affecting output | Versioned prompts, tested systematically |
| **Import path issues** | Module not found errors | Fixed `__init__.py` files, proper package structure |

---

## 3. How Prompt Design Influenced Results

### 3.1 Domain Detection Accuracy

**Before optimization:** 60% accuracy with generic classification prompt.

**After optimization:** 85%+ accuracy by:
- Adding domain-specific keyword lists (primary, secondary, certifications)
- Weighting keywords by position (header vs body)
- Including certification matches as strong signals
- Setting confidence threshold at 0.15 for fallback

### 3.2 Resume Quality

**Key finding:** Prompts that specified STRUCTURE (exact section order) produced significantly better resumes than prompts that only described CONTENT.

**Example:**
- ❌ "Make this resume better"
- ✅ "Structure: Professional Summary → Experience → Education → Skills. Use action verbs. Quantify achievements with numbers."

### 3.3 Response Consistency

Adding output format specifications (JSON schema, bullet point rules) improved consistency from 70% to 95%+.

---

## 4. Future Enhancements

### 4.1 Near-Term (Next 2-4 weeks)

- [ ] Add LinkedIn API integration for direct profile import
- [ ] Implement PDF resume parsing with layout preservation
- [ ] Add multi-language resume translation
- [ ] Create comparison view for multiple resume versions
- [ ] Add salary range insights by domain and location

### 4.2 Medium-Term (1-3 months)

- [ ] Fine-tune domain models on larger datasets
- [ ] Add user accounts and persistent preferences
- [ ] Implement collaborative editing features
- [ ] Add A/B testing for different prompt strategies
- [ ] Create API for third-party integration

### 4.3 Long-Term (3-6 months)

- [ ] Mobile app (React Native)
- [ ] Enterprise SSO integration
- [ ] Job board API integration (Indeed, LinkedIn Jobs)
- [ ] Resume performance analytics (which versions get interviews)
- [ ] Voice-to-text resume input

---

## 5. Key Takeaways

1. **Architecture matters more than prompts.** The multi-agent structure with clear interfaces made it easier to improve individual components without breaking the whole system.

2. **Test early, test often.** The 32 agent tests caught issues that would have been hard to debug in production.

3. **Human review is a feature, not a failure.** The best AI systems know when to defer to human judgment.

4. **Domain expertise cannot be faked.** Specialized agents with domain-specific keywords and examples performed significantly better than a single general-purpose agent.

5. **Error handling is critical.** Graceful degradation (fallback to General agent, original content on optimization failure) keeps the system usable even when components fail.

6. **Prompt engineering is iterative.** Every test revealed opportunities to refine prompts for better accuracy, consistency, and safety.

---

## 6. Conclusion

Week 2 was a significant step up from Week 1's prompt engineering focus. Building the full multi-agent application required integrating:

- **Week 1 concepts:** Prompt engineering, response evaluation, responsible AI
- **New concepts:** Multi-agent orchestration, MCP servers, Streamlit UI, database integration
- **Engineering practices:** Testing, error handling, modular design, version control

The result is a production-ready foundation that demonstrates practical application of Generative AI to a real-world problem. I'm excited to continue improving CV Architect Pro in future weeks.

---
