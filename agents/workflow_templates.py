"""
CV Architect Pro - Workflow Templates
Implements the Workflow Pattern for deterministic CV format templates.

Provides five distinct CV templates:
- Basic: Clean, ATS-friendly, single-column
- Optimal: Modern two-column with skills sidebar
- Premium: Executive-level with visual elements
- Academic: Publication-focused, research-heavy
- Creative: Portfolio-style for design/media roles

Each template is a reproducible workflow that takes extracted content
and produces formatted output ready for export.
"""

import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class TemplateType(Enum):
    """Available CV template types."""
    BASIC = "basic"
    OPTIMAL = "optimal"
    PREMIUM = "premium"
    ACADEMIC = "academic"
    CREATIVE = "creative"


@dataclass
class TemplateConfig:
    """Configuration for a CV template."""
    name: str
    template_type: TemplateType
    description: str
    best_for: List[str]
    ats_score_impact: int  # Estimated ATS compatibility impact (0-100)
    sections_order: List[str]
    color_scheme: Dict[str, str]
    font_config: Dict[str, Any]
    layout: str  # 'single-column', 'two-column', 'hybrid'
    page_limit: int
    special_features: List[str]


@dataclass
class FormattedCV:
    """Result of applying a CV template."""
    content: str
    template_used: str
    sections_rendered: List[str]
    estimated_pages: int
    ats_compatible: bool
    formatting_metadata: Dict[str, Any]
    rendered_at: str = field(default_factory=lambda: datetime.now().isoformat())


class WorkflowTemplates:
    """
    Implements the Workflow Pattern for CV format templates.
    
    Each template is a deterministic, reproducible workflow that:
    1. Takes structured resume data as input
    2. Applies template-specific formatting rules
    3. Renders sections in the correct order
    4. Validates against template constraints
    5. Produces formatted output ready for export
    """
    
    # ========================================================================
    # TEMPLATE DEFINITIONS
    # ========================================================================
    
    TEMPLATES = {
        'basic': TemplateConfig(
            name="Basic Professional",
            template_type=TemplateType.BASIC,
            description="Clean, ATS-optimized single-column layout. Maximizes compatibility with all applicant tracking systems.",
            best_for=[
                "First-time job seekers",
                "ATS-heavy application processes",
                "Traditional industries (government, education, healthcare)",
                "Online application forms that parse resumes",
            ],
            ats_score_impact=95,
            sections_order=[
                'contact_header',
                'professional_summary',
                'core_competencies',
                'professional_experience',
                'education',
                'certifications',
                'additional_information',
            ],
            color_scheme={
                'primary': '#1a1a1a',
                'secondary': '#333333',
                'accent': '#2c3e50',
                'background': '#ffffff',
                'text': '#1a1a1a',
                'divider': '#cccccc',
            },
            font_config={
                'family': 'Arial, Helvetica, sans-serif',
                'name_size': '24px',
                'heading_size': '14px',
                'body_size': '11px',
                'line_height': '1.4',
            },
            layout='single-column',
            page_limit=2,
            special_features=[
                'Maximum ATS compatibility',
                'Standard section headings',
                'No tables or columns',
                'Plain text bullet points',
                'Chronological format',
            ],
        ),
        'optimal': TemplateConfig(
            name="Optimal Modern",
            template_type=TemplateType.OPTIMAL,
            description="Modern two-column layout with a skills sidebar. Balances visual appeal with ATS compatibility.",
            best_for=[
                "Mid-career professionals",
                "Tech industry applications",
                "Roles requiring both hard and soft skills",
                "Companies using modern ATS systems",
            ],
            ats_score_impact=80,
            sections_order=[
                'contact_header',
                'professional_summary',
                'skills_sidebar',
                'professional_experience',
                'education',
                'certifications',
                'projects',
                'languages',
            ],
            color_scheme={
                'primary': '#1a237e',
                'secondary': '#283593',
                'accent': '#3949ab',
                'background': '#ffffff',
                'sidebar_bg': '#f5f7fa',
                'text': '#333333',
                'divider': '#e0e0e0',
            },
            font_config={
                'family': 'Calibri, Segoe UI, sans-serif',
                'name_size': '28px',
                'heading_size': '13px',
                'body_size': '10.5px',
                'line_height': '1.5',
            },
            layout='two-column',
            page_limit=2,
            special_features=[
                'Skills sidebar with visual indicators',
                'Professional summary highlight box',
                'Clean icon usage for contact info',
                'Subtle color accents',
                'Optimized for both ATS and human readers',
            ],
        ),
        'premium': TemplateConfig(
            name="Premium Executive",
            template_type=TemplateType.PREMIUM,
            description="Executive-level format with professional design elements. Ideal for senior roles and leadership positions.",
            best_for=[
                "C-suite and VP-level positions",
                "Management consulting",
                "Senior leadership roles",
                "Board member applications",
                "High-stakes executive searches",
            ],
            ats_score_impact=65,
            sections_order=[
                'executive_header',
                'executive_summary',
                'core_competencies_grid',
                'leadership_experience',
                'board_memberships',
                'education',
                'publications_speaking',
                'awards_honors',
            ],
            color_scheme={
                'primary': '#0d1b2a',
                'secondary': '#1b2838',
                'accent': '#415a77',
                'highlight': '#778da9',
                'background': '#ffffff',
                'text': '#1a1a1a',
                'divider': '#e0e0e0',
            },
            font_config={
                'family': 'Georgia, Garamond, serif',
                'name_size': '32px',
                'heading_size': '15px',
                'body_size': '11px',
                'line_height': '1.6',
            },
            layout='hybrid',
            page_limit=3,
            special_features=[
                'Executive summary with key metrics callout',
                'Leadership philosophy statement',
                'Board membership and advisory roles section',
                'Publications and speaking engagements',
                'Visual timeline of career progression',
                'Professional affiliations and networks',
            ],
        ),
        'academic': TemplateConfig(
            name="Academic & Research",
            template_type=TemplateType.ACADEMIC,
            description="Publication-focused CV format for academic, research, and scientific positions. Follows academic conventions.",
            best_for=[
                "University faculty positions",
                "Postdoctoral applications",
                "Research scientist roles",
                "Grant applications",
                "PhD program applications",
                "Academic conferences and speaking",
            ],
            ats_score_impact=70,
            sections_order=[
                'academic_header',
                'research_interests',
                'education_detailed',
                'research_experience',
                'publications',
                'grants_funding',
                'teaching_experience',
                'conference_presentations',
                'academic_service',
                'professional_memberships',
                'references',
            ],
            color_scheme={
                'primary': '#000000',
                'secondary': '#333333',
                'accent': '#666666',
                'background': '#ffffff',
                'text': '#000000',
                'divider': '#999999',
            },
            font_config={
                'family': 'Times New Roman, serif',
                'name_size': '22px',
                'heading_size': '13px',
                'body_size': '11px',
                'line_height': '1.5',
            },
            layout='single-column',
            page_limit=10,
            special_features=[
                'Publication list with citation formats',
                'Grant funding amounts and sources',
                'Teaching evaluations summary',
                'Research impact metrics',
                'Conference presentation history',
                'Academic service and committee work',
                'References available upon request',
            ],
        ),
        'creative': TemplateConfig(
            name="Creative Portfolio",
            template_type=TemplateType.CREATIVE,
            description="Portfolio-style format for creative industries. Emphasizes visual presentation and project work.",
            best_for=[
                "Graphic designers and artists",
                "UX/UI designers",
                "Content creators and writers",
                "Marketing and brand specialists",
                "Social media managers",
                "Creative directors",
                "Photographers and videographers",
            ],
            ats_score_impact=50,
            sections_order=[
                'creative_header',
                'creative_statement',
                'portfolio_highlights',
                'creative_experience',
                'technical_skills_visual',
                'selected_projects',
                'education',
                'exhibitions_shows',
                'clients_list',
                'testimonials',
            ],
            color_scheme={
                'primary': '#2d2d2d',
                'secondary': '#5c5c5c',
                'accent': '#e63946',
                'highlight': '#457b9d',
                'background': '#fafafa',
                'text': '#2d2d2d',
                'divider': '#e0e0e0',
            },
            font_config={
                'family': 'Montserrat, Helvetica Neue, sans-serif',
                'name_size': '30px',
                'heading_size': '14px',
                'body_size': '10.5px',
                'line_height': '1.6',
            },
            layout='hybrid',
            page_limit=2,
            special_features=[
                'Portfolio link integration',
                'Visual project highlights',
                'Creative tools proficiency display',
                'Client testimonial section',
                'Exhibition and show history',
                'Personal brand statement',
                'Social media and online presence links',
            ],
        ),
    }
    
    # ========================================================================
    # SECTION RENDERERS
    # ========================================================================
    
    @classmethod
    def apply_template(
        cls,
        content: str,
        template_type: str,
        extracted_data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> FormattedCV:
        """
        Apply a CV template to the given content.
        
        Args:
            content: The optimized resume content
            template_type: Template to apply ('basic', 'optimal', 'premium', 'academic', 'creative')
            extracted_data: Optional structured data from extraction stage
            metadata: Optional additional metadata
            
        Returns:
            FormattedCV with rendered content
        """
        template_type = template_type.lower()
        
        if template_type not in cls.TEMPLATES:
            logger.warning(f"Unknown template '{template_type}', falling back to 'basic'")
            template_type = 'basic'
        
        template = cls.TEMPLATES[template_type]
        extracted = extracted_data or {}
        
        # Parse content into sections if not already structured
        sections = cls._parse_content_to_sections(content, extracted)
        
        # Render sections in template order
        rendered_sections = []
        for section_name in template.sections_order:
            renderer_name = f"_render_{section_name}"
            renderer = getattr(cls, renderer_name, None)
            
            if renderer:
                try:
                    section_content = sections.get(section_name, '')
                    rendered = renderer(section_content, template, extracted)
                    if rendered:
                        rendered_sections.append(rendered)
                except Exception as e:
                    logger.warning(f"Failed to render section '{section_name}': {e}")
            else:
                # Use generic renderer
                section_content = sections.get(section_name, '')
                if section_content:
                    rendered_sections.append(cls._render_generic_section(
                        section_name, section_content, template
                    ))
        
        # Combine all rendered sections
        formatted_content = cls._combine_sections(rendered_sections, template)
        
        # Calculate estimated pages
        estimated_pages = cls._estimate_pages(formatted_content, template)
        
        return FormattedCV(
            content=formatted_content,
            template_used=template.name,
            sections_rendered=[s for s in template.sections_order if s in sections],
            estimated_pages=estimated_pages,
            ats_compatible=template.ats_score_impact >= 70,
            formatting_metadata={
                'template_config': {
                    'name': template.name,
                    'layout': template.layout,
                    'page_limit': template.page_limit,
                    'ats_score_impact': template.ats_score_impact,
                },
                'font_config': template.font_config,
                'color_scheme': template.color_scheme,
                'applied_at': datetime.now().isoformat(),
                **(metadata or {}),
            },
        )
    
    @classmethod
    def _parse_content_to_sections(
        cls, content: str, extracted: Dict[str, Any]
    ) -> Dict[str, str]:
        """Parse raw content into named sections."""
        sections = {}
        
        # Use extracted sections if available
        if 'sections' in extracted:
            sections.update(extracted['sections'])
        
        # Parse from content using section header detection
        current_section = 'header'
        current_lines = []
        
        section_patterns = {
            'professional_summary': [r'(?:PROFESSIONAL\s+)?SUMMARY', r'PROFILE', r'OBJECTIVE'],
            'professional_experience': [r'EXPERIENCE', r'WORK\s+(?:EXPERIENCE|HISTORY)', r'EMPLOYMENT'],
            'education': [r'EDUCATION', r'ACADEMIC\s+(?:BACKGROUND|QUALIFICATIONS)'],
            'skills_sidebar': [r'SKILLS', r'CORE\s+COMPETENCIES', r'TECHNICAL\s+SKILLS'],
            'certifications': [r'CERTIFICATIONS?', r'LICENSES?'],
            'projects': [r'PROJECTS?', r'PORTFOLIO'],
            'publications': [r'PUBLICATIONS?', r'RESEARCH', r'PAPERS?'],
            'awards_honors': [r'AWARDS?', r'HONORS?', r'ACHIEVEMENTS?'],
            'languages': [r'LANGUAGES?'],
        }
        
        for line in content.split('\n'):
            line_stripped = line.strip()
            line_upper = line_stripped.upper().rstrip(':')
            
            found_section = None
            for section_name, patterns in section_patterns.items():
                for pattern in patterns:
                    if re.match(f'^{pattern}$', line_upper, re.IGNORECASE):
                        found_section = section_name
                        break
                if found_section:
                    break
            
            if found_section:
                if current_lines:
                    sections[current_section] = '\n'.join(current_lines).strip()
                current_section = found_section
                current_lines = []
            else:
                current_lines.append(line)
        
        if current_lines:
            sections[current_section] = '\n'.join(current_lines).strip()
        
        return sections
    
    @classmethod
    def _render_contact_header(
        cls, content: str, template: TemplateConfig, extracted: Dict[str, Any]
    ) -> str:
        """Render contact header section."""
        lines = []
        
        name = extracted.get('name', '')
        email = extracted.get('email', '')
        phone = extracted.get('phone', '')
        linkedin = extracted.get('linkedin', '')
        location = extracted.get('location', '')
        
        if template.template_type == TemplateType.BASIC:
            # Clean, centered header
            if name:
                lines.append(name.upper())
                lines.append('-' * len(name))
                lines.append('')
            
            contact_parts = []
            if email:
                contact_parts.append(email)
            if phone:
                contact_parts.append(phone)
            if location:
                contact_parts.append(location)
            if linkedin:
                contact_parts.append(linkedin)
            
            if contact_parts:
                lines.append(' | '.join(contact_parts))
                lines.append('')
        
        elif template.template_type == TemplateType.OPTIMAL:
            # Modern header with icon indicators
            if name:
                lines.append(f"╔{'═' * 58}╗")
                lines.append(f"║  {name.center(52)}  ║")
                lines.append(f"╚{'═' * 58}╝")
                lines.append('')
            
            contact_parts = []
            if email:
                contact_parts.append(f"✉ {email}")
            if phone:
                contact_parts.append(f"☎ {phone}")
            if location:
                contact_parts.append(f"📍 {location}")
            if linkedin:
                contact_parts.append(f"🔗 {linkedin}")
            
            if contact_parts:
                lines.append(' │ '.join(contact_parts))
                lines.append('')
        
        elif template.template_type == TemplateType.PREMIUM:
            # Executive header
            if name:
                lines.append('╔' + '═' * 58 + '╗')
                lines.append(f'║  ✦ {name.center(50)} ✦  ║')
                lines.append('║' + ' ' * 58 + '║')
                
                if extracted.get('headline'):
                    headline = extracted['headline'][:50]
                    lines.append(f'║  {headline.center(52)}  ║')
                
                lines.append('╚' + '═' * 58 + '╝')
                lines.append('')
            
            contact_parts = []
            if email:
                contact_parts.append(email)
            if phone:
                contact_parts.append(phone)
            if linkedin:
                contact_parts.append(linkedin)
            
            if contact_parts:
                lines.append(' │ '.join(contact_parts))
                lines.append('')
        
        else:
            # Default simple header
            if name:
                lines.append(name)
            if content:
                lines.append(content)
        
        return '\n'.join(lines)
    
    @classmethod
    def _render_professional_summary(
        cls, content: str, template: TemplateConfig, extracted: Dict[str, Any]
    ) -> str:
        """Render professional summary section."""
        if not content and not extracted.get('summary_section'):
            return ''
        
        summary_text = content or extracted.get('summary_section', '')
        
        lines = []
        
        if template.template_type == TemplateType.PREMIUM:
            lines.append('┌─ EXECUTIVE SUMMARY ' + '─' * 38 + '┐')
            for line in summary_text.split('\n')[:5]:
                lines.append(f'│ {line.strip()[:55].ljust(55)} │')
            lines.append('└' + '─' * 53 + '┘')
        else:
            lines.append('PROFESSIONAL SUMMARY')
            lines.append('-' * 25)
            lines.append(summary_text)
        
        lines.append('')
        return '\n'.join(lines)
    
    @classmethod
    def _render_core_competencies(
        cls, content: str, template: TemplateConfig, extracted: Dict[str, Any]
    ) -> str:
        """Render core competencies / skills section."""
        skills = extracted.get('top_skills', [])
        if not skills and not content:
            return ''
        
        lines = []
        
        if template.template_type == TemplateType.OPTIMAL:
            lines.append('┌─ SKILLS & EXPERTISE ' + '─' * 38 + '┐')
            for i in range(0, min(len(skills), 12), 2):
                skill1 = skills[i] if i < len(skills) else ''
                skill2 = skills[i + 1] if i + 1 < len(skills) else ''
                line = f'│ • {skill1:<25}'
                if skill2:
                    line += f' • {skill2:<25}'
                lines.append(line.ljust(57) + '│')
            lines.append('└' + '─' * 53 + '┘')
        else:
            lines.append('CORE COMPETENCIES')
            lines.append('-' * 25)
            skill_list = skills[:15] if skills else content.split('\n')
            lines.append(' • '.join(str(s) for s in skill_list))
        
        lines.append('')
        return '\n'.join(lines)
    
    @classmethod
    def _render_professional_experience(
        cls, content: str, template: TemplateConfig, extracted: Dict[str, Any]
    ) -> str:
        """Render professional experience section."""
        if not content:
            return ''
        
        lines = []
        
        heading = 'PROFESSIONAL EXPERIENCE'
        if template.template_type == TemplateType.PREMIUM:
            heading = 'LEADERSHIP EXPERIENCE'
        elif template.template_type == TemplateType.CREATIVE:
            heading = 'CREATIVE EXPERIENCE'
        
        lines.append(heading)
        lines.append('-' * len(heading))
        lines.append(content)
        lines.append('')
        
        return '\n'.join(lines)
    
    @classmethod
    def _render_education(
        cls, content: str, template: TemplateConfig, extracted: Dict[str, Any]
    ) -> str:
        """Render education section."""
        if not content:
            return ''
        
        lines = []
        lines.append('EDUCATION')
        lines.append('-' * 15)
        lines.append(content)
        lines.append('')
        
        return '\n'.join(lines)
    
    @classmethod
    def _render_certifications(
        cls, content: str, template: TemplateConfig, extracted: Dict[str, Any]
    ) -> str:
        """Render certifications section."""
        if not content:
            return ''
        
        lines = []
        lines.append('CERTIFICATIONS & LICENSES')
        lines.append('-' * 30)
        lines.append(content)
        lines.append('')
        
        return '\n'.join(lines)
    
    @classmethod
    def _render_generic_section(
        cls, section_name: str, content: str, template: TemplateConfig
    ) -> str:
        """Render a generic section with appropriate heading."""
        if not content:
            return ''
        
        heading = section_name.replace('_', ' ').title()
        
        lines = []
        lines.append(heading)
        lines.append('-' * len(heading))
        lines.append(content)
        lines.append('')
        
        return '\n'.join(lines)
    
    @classmethod
    def _combine_sections(cls, sections: List[str], template: TemplateConfig) -> str:
        """Combine rendered sections with appropriate spacing."""
        return '\n'.join(s for s in sections if s)
    
    @classmethod
    def _estimate_pages(cls, content: str, template: TemplateConfig) -> int:
        """Estimate the number of pages for the formatted content."""
        words = len(content.split())
        
        # Rough estimation based on words per page for the template
        words_per_page = {
            'single-column': 500,
            'two-column': 450,
            'hybrid': 480,
        }
        
        wpp = words_per_page.get(template.layout, 500)
        estimated = max(1, round(words / wpp))
        
        # Cap at template's page limit
        return min(estimated, template.page_limit)
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    @classmethod
    def get_template_config(cls, template_type: str) -> Optional[TemplateConfig]:
        """Get configuration for a specific template."""
        return cls.TEMPLATES.get(template_type.lower())
    
    @classmethod
    def list_templates(cls) -> List[Dict[str, Any]]:
        """List all available templates with their descriptions."""
        return [
            {
                'id': t_id,
                'name': config.name,
                'description': config.description,
                'best_for': config.best_for,
                'ats_score_impact': config.ats_score_impact,
                'layout': config.layout,
                'page_limit': config.page_limit,
                'special_features': config.special_features,
            }
            for t_id, config in cls.TEMPLATES.items()
        ]
    
    @classmethod
    def recommend_template(
        cls,
        industry: Optional[str] = None,
        experience_level: Optional[str] = None,
        ats_priority: bool = True,
    ) -> str:
        """
        Recommend the best template based on user context.
        
        Args:
            industry: Target industry
            experience_level: 'entry', 'mid', 'senior', 'executive'
            ats_priority: Whether ATS compatibility is the priority
            
        Returns:
            Recommended template ID
        """
        # ATS-priority always recommends basic
        if ats_priority:
            return 'basic'
        
        # Executive always gets premium
        if experience_level and experience_level.lower() in ('senior', 'executive', 'c-suite'):
            return 'premium'
        
        # Industry-specific recommendations
        industry_recommendations = {
            'academic': 'academic',
            'research': 'academic',
            'education': 'academic',
            'creative': 'creative',
            'design': 'creative',
            'media': 'creative',
            'marketing': 'creative',
            'technology': 'optimal',
            'engineering': 'optimal',
            'healthcare': 'basic',
            'legal': 'basic',
            'government': 'basic',
        }
        
        if industry:
            for key, template in industry_recommendations.items():
                if key in industry.lower():
                    return template
        
        # Default to optimal for most professionals
        if experience_level and experience_level.lower() == 'mid':
            return 'optimal'
        
        return 'basic'
    
    @classmethod
    def compare_templates(cls, template_ids: List[str]) -> Dict[str, Any]:
        """Compare multiple templates side by side."""
        comparison = {}
        
        for t_id in template_ids:
            config = cls.TEMPLATES.get(t_id.lower())
            if config:
                comparison[t_id] = {
                    'name': config.name,
                    'ats_score_impact': config.ats_score_impact,
                    'layout': config.layout,
                    'page_limit': config.page_limit,
                    'best_for': config.best_for[:3],
                    'sections_count': len(config.sections_order),
                }
        
        return comparison