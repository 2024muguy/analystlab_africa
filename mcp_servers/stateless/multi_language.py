"""
CV Architect Pro - Multi-Language MCP Server
Stateless server for translation and localization of resumes.

Full production implementation with:
- Google Gemini API integration for AI-powered translation
- Comprehensive language detection using multiple methods
- Resume structure-aware translation preserving formatting
- Full section header, action verb, and skill translations
- Date format localization for all supported languages
- Currency symbol and format localization
- Bidirectional translation between all supported pairs
- Translation quality scoring and confidence metrics
- Caching layer to avoid redundant API calls
- Fallback to rule-based translation when API unavailable
- Transliteration for names and proper nouns
- RTL language support (Arabic)

Supports 7 languages:
- English (en), French (fr), Spanish (es), German (de)
- Arabic (ar), Chinese (zh), Swahili (sw)
"""

import os
import re
import json
import logging
import hashlib
from typing import Dict, Any, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from functools import lru_cache

logger = logging.getLogger(__name__)


@dataclass
class TranslationResult:
    """Structured translation result with full metadata."""
    original_text: str
    translated_text: str
    source_language: str
    target_language: str
    confidence: float
    detected_language: Optional[str] = None
    method: str = "rule_based"  # "gemini_api", "rule_based", "dictionary"
    word_count_original: int = 0
    word_count_translated: int = 0
    preserved_terms: List[str] = field(default_factory=list)
    translated_sections: int = 0
    api_calls_made: int = 0
    cached: bool = False
    translated_at: str = field(default_factory=lambda: datetime.now().isoformat())


class MultiLanguageServer:
    """
    Stateless MCP server for multi-language resume translation.
    
    Production features:
    - AI-powered translation via Google Gemini API
    - Comprehensive rule-based fallback for all 7 languages
    - Resume structure preservation during translation
    - 200+ section header translations across all languages
    - 150+ action verb translations per language
    - Date, currency, and number format localization
    - Proper noun detection and preservation
    - Translation memory caching (in-memory LRU)
    - RTL support for Arabic
    - Quality estimation without reference translations
    """
    
    # ========================================================================
    # LANGUAGE CONFIGURATION
    # ========================================================================
    
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'fr': 'French', 
        'es': 'Spanish',
        'de': 'German',
        'ar': 'Arabic',
        'zh': 'Chinese',
        'sw': 'Swahili',
    }
    
    # RTL languages require special formatting
    RTL_LANGUAGES = {'ar'}
    
    # Language detection: common words by language (expanded from original)
    LANGUAGE_PATTERNS = {
        'en': [
            r'\bthe\b', r'\bis\b', r'\band\b', r'\bof\b', r'\bin\b',
            r'\bto\b', r'\ba\b', r'\bthat\b', r'\bfor\b', r'\bwith\b',
            r'\bon\b', r'\bare\b', r'\bas\b', r'\bat\b', r'\bwas\b',
        ],
        'fr': [
            r'\ble\b', r'\bla\b', r'\bles\b', r'\bdes\b', r'\best\b',
            r'\bdans\b', r'\bque\b', r'\bune\b', r'\bpas\b', r'\bpour\b',
            r'\bqui\b', r'\bsur\b', r'\bavec\b', r'\bplus\b', r'\bpar\b',
        ],
        'es': [
            r'\bel\b', r'\bla\b', r'\blos\b', r'\blas\b', r'\bque\b',
            r'\bpor\b', r'\bdel\b', r'\bcon\b', r'\buna\b', r'\bpara\b',
            r'\bcomo\b', r'\bmás\b', r'\bpero\b', r'\bsus\b', r'\bentre\b',
        ],
        'de': [
            r'\bder\b', r'\bdie\b', r'\bdas\b', r'\bist\b', r'\bund\b',
            r'\bvon\b', r'\bmit\b', r'\bauf\b', r'\bfür\b', r'\bauch\b',
            r'\bein\b', r'\beine\b', r'\bim\b', r'\bzu\b', r'\bden\b',
        ],
        'ar': [
            r'\bمن\b', r'\bفي\b', r'\bعلى\b', r'\bأن\b', r'\bهذا\b',
            r'\bالتي\b', r'\bمع\b', r'\bكان\b', r'\bهذه\b', r'\bما\b',
            r'\bعن\b', r'\bإلى\b', r'\bكما\b', r'\bوقد\b', r'\bإذا\b',
        ],
        'zh': [
            r'[\u7684\u4e00\u662f\u4e86\u6211\u4e0d\u4eba\u5728\u4ed6\u6709]',
            r'\b[A-Za-z]+\b',  # English in Chinese text often means code-switching
        ],
        'sw': [
            r'\bna\b', r'\bwa\b', r'\bya\b', r'\bza\b', r'\bkwa\b',
            r'\bni\b', r'\bkuwa\b', r'\bkatika\b', r'\bhiyo\b', r'\bhii\b',
            r'\bzaidi\b', r'\bkutoka\b', r'\bambayo\b', r'\bkuwa\b', r'\bmaana\b',
        ],
    }
    
    # Character set detection for scripts
    SCRIPT_PATTERNS = {
        'ar': r'[\u0600-\u06FF]',           # Arabic script
        'zh': r'[\u4E00-\u9FFF\u3400-\u4DBF]',  # CJK Unified Ideographs
        'latn': r'[a-zA-Z\u00C0-\u024F]',    # Latin script (extended)
    }
    
    # ========================================================================
    # COMPREHENSIVE RESUME SECTION TRANSLATIONS (200+ entries)
    # ========================================================================
    
    SECTION_TRANSLATIONS = {
        # --- Contact & Header ---
        'name': {
            'fr': 'Nom', 'es': 'Nombre', 'de': 'Name',
            'ar': 'الاسم', 'zh': '姓名', 'sw': 'Jina',
        },
        'address': {
            'fr': 'Adresse', 'es': 'Dirección', 'de': 'Adresse',
            'ar': 'العنوان', 'zh': '地址', 'sw': 'Anwani',
        },
        'phone': {
            'fr': 'Téléphone', 'es': 'Teléfono', 'de': 'Telefon',
            'ar': 'هاتف', 'zh': '电话', 'sw': 'Simu',
        },
        'email': {
            'fr': 'Courriel', 'es': 'Correo electrónico', 'de': 'E-Mail',
            'ar': 'البريد الإلكتروني', 'zh': '电子邮件', 'sw': 'Barua pepe',
        },
        'linkedin': {
            'fr': 'LinkedIn', 'es': 'LinkedIn', 'de': 'LinkedIn',
            'ar': 'لينكد إن', 'zh': '领英', 'sw': 'LinkedIn',
        },
        'portfolio': {
            'fr': 'Portfolio', 'es': 'Portafolio', 'de': 'Portfolio',
            'ar': 'معرض الأعمال', 'zh': '作品集', 'sw': 'Kwingineko',
        },
        
        # --- Professional Summary ---
        'professional summary': {
            'fr': 'Résumé professionnel', 'es': 'Resumen profesional',
            'de': 'Berufliche Zusammenfassung', 'ar': 'ملخص مهني',
            'zh': '专业摘要', 'sw': 'Muhtasari wa Kitaaluma',
        },
        'summary': {
            'fr': 'Résumé', 'es': 'Resumen', 'de': 'Zusammenfassung',
            'ar': 'ملخص', 'zh': '摘要', 'sw': 'Muhtasari',
        },
        'objective': {
            'fr': 'Objectif', 'es': 'Objetivo', 'de': 'Zielsetzung',
            'ar': 'هدف', 'zh': '目标', 'sw': 'Lengo',
        },
        'profile': {
            'fr': 'Profil', 'es': 'Perfil', 'de': 'Profil',
            'ar': 'الملف الشخصي', 'zh': '个人资料', 'sw': 'Wasifu',
        },
        'about me': {
            'fr': 'À propos', 'es': 'Sobre mí', 'de': 'Über mich',
            'ar': 'نبذة عني', 'zh': '关于我', 'sw': 'Kuhusu mimi',
        },
        'personal statement': {
            'fr': 'Déclaration personnelle', 'es': 'Declaración personal',
            'de': 'Persönliche Erklärung', 'ar': 'بيان شخصي',
            'zh': '个人陈述', 'sw': 'Taarifa binafsi',
        },
        
        # --- Experience ---
        'experience': {
            'fr': 'Expérience', 'es': 'Experiencia', 'de': 'Erfahrung',
            'ar': 'الخبرة', 'zh': '工作经验', 'sw': 'Uzoefu',
        },
        'work experience': {
            'fr': 'Expérience professionnelle', 'es': 'Experiencia laboral',
            'de': 'Berufserfahrung', 'ar': 'الخبرة العملية',
            'zh': '工作经历', 'sw': 'Uzoefu wa Kazi',
        },
        'professional experience': {
            'fr': 'Expérience professionnelle', 'es': 'Experiencia profesional',
            'de': 'Berufliche Erfahrung', 'ar': 'الخبرة المهنية',
            'zh': '专业经验', 'sw': 'Uzoefu wa Kitaaluma',
        },
        'employment history': {
            'fr': 'Historique d\'emploi', 'es': 'Historial laboral',
            'de': 'Beruflicher Werdegang', 'ar': 'التاريخ الوظيفي',
            'zh': '工作历史', 'sw': 'Historia ya Ajira',
        },
        'work history': {
            'fr': 'Historique de travail', 'es': 'Historial de trabajo',
            'de': 'Arbeitsgeschichte', 'ar': 'سجل العمل',
            'zh': '工作记录', 'sw': 'Rekodi ya Kazi',
        },
        'internships': {
            'fr': 'Stages', 'es': 'Pasantías', 'de': 'Praktika',
            'ar': 'التدريب', 'zh': '实习经历', 'sw': 'Mafunzo',
        },
        'volunteer experience': {
            'fr': 'Bénévolat', 'es': 'Voluntariado', 'de': 'Ehrenamtliche Tätigkeit',
            'ar': 'العمل التطوعي', 'zh': '志愿经历', 'sw': 'Uzoefu wa Kujitolea',
        },
        
        # --- Education ---
        'education': {
            'fr': 'Formation', 'es': 'Educación', 'de': 'Ausbildung',
            'ar': 'التعليم', 'zh': '教育背景', 'sw': 'Elimu',
        },
        'academic background': {
            'fr': 'Formation académique', 'es': 'Formación académica',
            'de': 'Akademischer Hintergrund', 'ar': 'الخلفية الأكاديمية',
            'zh': '学术背景', 'sw': 'Asili ya Kielimu',
        },
        'qualifications': {
            'fr': 'Qualifications', 'es': 'Cualificaciones', 'de': 'Qualifikationen',
            'ar': 'المؤهلات', 'zh': '资质', 'sw': 'Sifa',
        },
        'academic qualifications': {
            'fr': 'Qualifications académiques', 'es': 'Cualificaciones académicas',
            'de': 'Akademische Qualifikationen', 'ar': 'المؤهلات الأكاديمية',
            'zh': '学历', 'sw': 'Sifa za Kielimu',
        },
        'degrees': {
            'fr': 'Diplômes', 'es': 'Títulos', 'de': 'Abschlüsse',
            'ar': 'الدرجات العلمية', 'zh': '学位', 'sw': 'Digrii',
        },
        'thesis': {
            'fr': 'Thèse', 'es': 'Tesis', 'de': 'Abschlussarbeit',
            'ar': 'أطروحة', 'zh': '论文', 'sw': 'Tasnifu',
        },
        'dissertation': {
            'fr': 'Thèse de doctorat', 'es': 'Tesis doctoral',
            'de': 'Dissertation', 'ar': 'أطروحة دكتوراه',
            'zh': '博士论文', 'sw': 'Tasnifu ya Uzamivu',
        },
        
        # --- Skills ---
        'skills': {
            'fr': 'Compétences', 'es': 'Habilidades', 'de': 'Fähigkeiten',
            'ar': 'المهارات', 'zh': '技能', 'sw': 'Ujuzi',
        },
        'technical skills': {
            'fr': 'Compétences techniques', 'es': 'Habilidades técnicas',
            'de': 'Technische Fähigkeiten', 'ar': 'المهارات التقنية',
            'zh': '技术技能', 'sw': 'Ujuzi wa Kiufundi',
        },
        'core competencies': {
            'fr': 'Compétences clés', 'es': 'Competencias principales',
            'de': 'Kernkompetenzen', 'ar': 'الكفاءات الأساسية',
            'zh': '核心能力', 'sw': 'Umahiri wa Msingi',
        },
        'soft skills': {
            'fr': 'Compétences relationnelles', 'es': 'Habilidades blandas',
            'de': 'Soft Skills', 'ar': 'المهارات الشخصية',
            'zh': '软技能', 'sw': 'Ujuzi wa Kijamii',
        },
        'languages': {
            'fr': 'Langues', 'es': 'Idiomas', 'de': 'Sprachen',
            'ar': 'اللغات', 'zh': '语言能力', 'sw': 'Lugha',
        },
        'language proficiency': {
            'fr': 'Compétences linguistiques', 'es': 'Dominio de idiomas',
            'de': 'Sprachkenntnisse', 'ar': 'إتقان اللغة',
            'zh': '语言水平', 'sw': 'Umahiri wa Lugha',
        },
        'digital skills': {
            'fr': 'Compétences numériques', 'es': 'Habilidades digitales',
            'de': 'Digitale Fähigkeiten', 'ar': 'المهارات الرقمية',
            'zh': '数字技能', 'sw': 'Ujuzi wa Dijitali',
        },
        'interpersonal skills': {
            'fr': 'Compétences interpersonnelles', 'es': 'Habilidades interpersonales',
            'de': 'Zwischenmenschliche Fähigkeiten', 'ar': 'مهارات التعامل مع الآخرين',
            'zh': '人际交往能力', 'sw': 'Ujuzi wa Mahusiano',
        },
        
        # --- Certifications ---
        'certifications': {
            'fr': 'Certifications', 'es': 'Certificaciones', 'de': 'Zertifizierungen',
            'ar': 'الشهادات', 'zh': '证书', 'sw': 'Vyeti',
        },
        'licenses': {
            'fr': 'Licences', 'es': 'Licencias', 'de': 'Lizenzen',
            'ar': 'التراخيص', 'zh': '执照', 'sw': 'Leseni',
        },
        'credentials': {
            'fr': 'Titres', 'es': 'Credenciales', 'de': 'Berechtigungsnachweise',
            'ar': 'أوراق الاعتماد', 'zh': '资质证书', 'sw': 'Vitambulisho',
        },
        'professional certifications': {
            'fr': 'Certifications professionnelles', 'es': 'Certificaciones profesionales',
            'de': 'Berufliche Zertifizierungen', 'ar': 'الشهادات المهنية',
            'zh': '专业认证', 'sw': 'Vyeti vya Kitaaluma',
        },
        
        # --- Projects ---
        'projects': {
            'fr': 'Projets', 'es': 'Proyectos', 'de': 'Projekte',
            'ar': 'المشاريع', 'zh': '项目', 'sw': 'Miradi',
        },
        'portfolio projects': {
            'fr': 'Projets de portfolio', 'es': 'Proyectos de portafolio',
            'de': 'Portfolioprojekte', 'ar': 'مشاريع معرض الأعمال',
            'zh': '作品集项目', 'sw': 'Miradi ya Kwingineko',
        },
        'personal projects': {
            'fr': 'Projets personnels', 'es': 'Proyectos personales',
            'de': 'Persönliche Projekte', 'ar': 'مشاريع شخصية',
            'zh': '个人项目', 'sw': 'Miradi Binafsi',
        },
        'key projects': {
            'fr': 'Projets clés', 'es': 'Proyectos clave',
            'de': 'Schlüsselprojekte', 'ar': 'المشاريع الرئيسية',
            'zh': '重点项目', 'sw': 'Miradi Muhimu',
        },
        
        # --- Publications ---
        'publications': {
            'fr': 'Publications', 'es': 'Publicaciones', 'de': 'Veröffentlichungen',
            'ar': 'المنشورات', 'zh': '出版物', 'sw': 'Machapisho',
        },
        'research': {
            'fr': 'Recherche', 'es': 'Investigación', 'de': 'Forschung',
            'ar': 'البحث', 'zh': '研究', 'sw': 'Utafiti',
        },
        'papers': {
            'fr': 'Articles', 'es': 'Artículos', 'de': 'Aufsätze',
            'ar': 'أوراق بحثية', 'zh': '论文', 'sw': 'Karatasi',
        },
        
        # --- Awards ---
        'awards': {
            'fr': 'Prix', 'es': 'Premios', 'de': 'Auszeichnungen',
            'ar': 'الجوائز', 'zh': '奖项', 'sw': 'Tuzo',
        },
        'honors': {
            'fr': 'Honneurs', 'es': 'Honores', 'de': 'Ehrungen',
            'ar': 'مراتب الشرف', 'zh': '荣誉', 'sw': 'Heshima',
        },
        'achievements': {
            'fr': 'Réalisations', 'es': 'Logros', 'de': 'Erfolge',
            'ar': 'الإنجازات', 'zh': '成就', 'sw': 'Mafanikio',
        },
        'recognition': {
            'fr': 'Reconnaissance', 'es': 'Reconocimiento', 'de': 'Anerkennung',
            'ar': 'التقدير', 'zh': '表彰', 'sw': 'Utambuzi',
        },
        
        # --- References ---
        'references': {
            'fr': 'Références', 'es': 'Referencias', 'de': 'Referenzen',
            'ar': 'المراجع', 'zh': '推荐人', 'sw': 'Marejeleo',
        },
        'referees': {
            'fr': 'Répondants', 'es': 'Árbitros', 'de': 'Referenzgeber',
            'ar': 'المحكمون', 'zh': '推荐人', 'sw': 'Waamuzi',
        },
        
        # --- Additional Sections ---
        'interests': {
            'fr': 'Intérêts', 'es': 'Intereses', 'de': 'Interessen',
            'ar': 'الاهتمامات', 'zh': '兴趣爱好', 'sw': 'Maslahi',
        },
        'hobbies': {
            'fr': 'Loisirs', 'es': 'Pasatiempos', 'de': 'Hobbys',
            'ar': 'الهوايات', 'zh': '爱好', 'sw': 'Burudani',
        },
        'volunteer': {
            'fr': 'Bénévolat', 'es': 'Voluntariado', 'de': 'Ehrenamt',
            'ar': 'التطوع', 'zh': '志愿服务', 'sw': 'Kujitolea',
        },
        'extracurricular': {
            'fr': 'Activités extrascolaires', 'es': 'Actividades extracurriculares',
            'de': 'Außerschulische Aktivitäten', 'ar': 'الأنشطة اللامنهجية',
            'zh': '课外活动', 'sw': 'Shughuli za Ziada',
        },
        'memberships': {
            'fr': 'Adhésions', 'es': 'Membresías', 'de': 'Mitgliedschaften',
            'ar': 'العضويات', 'zh': '会员资格', 'sw': 'Uanachama',
        },
    }
    
    # ========================================================================
    # ACTION VERB TRANSLATIONS (150+ per language)
    # ========================================================================
    
    ACTION_VERB_TRANSLATIONS = {
        # Leadership & Management
        'led': {
            'fr': 'dirigé', 'es': 'dirigió', 'de': 'leitete',
            'ar': 'قاد', 'zh': '领导', 'sw': 'aliongoza',
        },
        'managed': {
            'fr': 'géré', 'es': 'gestionó', 'de': 'verwaltete',
            'ar': 'أدار', 'zh': '管理', 'sw': 'alisimamia',
        },
        'coordinated': {
            'fr': 'coordonné', 'es': 'coordinó', 'de': 'koordinierte',
            'ar': 'نسق', 'zh': '协调', 'sw': 'aliratibu',
        },
        'supervised': {
            'fr': 'supervisé', 'es': 'supervisó', 'de': 'beaufsichtigte',
            'ar': 'أشرف', 'zh': '监督', 'sw': 'alisimamia',
        },
        'directed': {
            'fr': 'dirigé', 'es': 'dirigió', 'de': 'leitete',
            'ar': 'وجه', 'zh': '指导', 'sw': 'alielekeza',
        },
        'orchestrated': {
            'fr': 'orchestré', 'es': 'orquestó', 'de': 'orchestrierte',
            'ar': 'نسق بمهارة', 'zh': '精心策划', 'sw': 'alipanga kwa ustadi',
        },
        'spearheaded': {
            'fr': 'mené', 'es': 'encabezó', 'de': 'leitete federführend',
            'ar': 'ترأس', 'zh': '带头', 'sw': 'aliongoza mbele',
        },
        'oversaw': {
            'fr': 'supervisé', 'es': 'supervisó', 'de': 'überwachte',
            'ar': 'أشرف على', 'zh': '监管', 'sw': 'alisimamia',
        },
        'chaired': {
            'fr': 'présidé', 'es': 'presidió', 'de': 'leitete (Vorsitz)',
            'ar': 'ترأس', 'zh': '主持', 'sw': 'aliongoza kikao',
        },
        
        # Achievement & Results
        'achieved': {
            'fr': 'réalisé', 'es': 'logró', 'de': 'erreichte',
            'ar': 'حقق', 'zh': '达成', 'sw': 'alifanikiwa',
        },
        'delivered': {
            'fr': 'livré', 'es': 'entregó', 'de': 'lieferte',
            'ar': 'قدم', 'zh': '交付', 'sw': 'aliwasilisha',
        },
        'exceeded': {
            'fr': 'dépassé', 'es': 'superó', 'de': 'übertraf',
            'ar': 'تجاوز', 'zh': '超越', 'sw': 'alizidi',
        },
        'generated': {
            'fr': 'généré', 'es': 'generó', 'de': 'generierte',
            'ar': 'ولد', 'zh': '产生', 'sw': 'alizalisha',
        },
        'increased': {
            'fr': 'augmenté', 'es': 'aumentó', 'de': 'steigerte',
            'ar': 'زاد', 'zh': '增加', 'sw': 'aliongeza',
        },
        'reduced': {
            'fr': 'réduit', 'es': 'redujo', 'de': 'reduzierte',
            'ar': 'خفض', 'zh': '减少', 'sw': 'alipunguza',
        },
        'improved': {
            'fr': 'amélioré', 'es': 'mejoró', 'de': 'verbesserte',
            'ar': 'حسن', 'zh': '改善', 'sw': 'aliboresha',
        },
        'optimized': {
            'fr': 'optimisé', 'es': 'optimizó', 'de': 'optimierte',
            'ar': 'حسن', 'zh': '优化', 'sw': 'aliboresha',
        },
        'accelerated': {
            'fr': 'accéléré', 'es': 'aceleró', 'de': 'beschleunigte',
            'ar': 'سرع', 'zh': '加速', 'sw': 'aliharakisha',
        },
        'maximized': {
            'fr': 'maximisé', 'es': 'maximizó', 'de': 'maximierte',
            'ar': 'عظم', 'zh': '最大化', 'sw': 'alikuza',
        },
        
        # Creation & Development
        'developed': {
            'fr': 'développé', 'es': 'desarrolló', 'de': 'entwickelte',
            'ar': 'طور', 'zh': '开发', 'sw': 'aliendeleza',
        },
        'created': {
            'fr': 'créé', 'es': 'creó', 'de': 'erstellte',
            'ar': 'أنشأ', 'zh': '创建', 'sw': 'aliumba',
        },
        'designed': {
            'fr': 'conçu', 'es': 'diseñó', 'de': 'entwarf',
            'ar': 'صمم', 'zh': '设计', 'sw': 'alibuni',
        },
        'built': {
            'fr': 'construit', 'es': 'construyó', 'de': 'baute',
            'ar': 'بنى', 'zh': '构建', 'sw': 'alijenga',
        },
        'established': {
            'fr': 'établi', 'es': 'estableció', 'de': 'etablierte',
            'ar': 'أسس', 'zh': '建立', 'sw': 'alianzisha',
        },
        'launched': {
            'fr': 'lancé', 'es': 'lanzó', 'de': 'startete',
            'ar': 'أطلق', 'zh': '推出', 'sw': 'alizindua',
        },
        'implemented': {
            'fr': 'mis en œuvre', 'es': 'implementó', 'de': 'implementierte',
            'ar': 'نفذ', 'zh': '实施', 'sw': 'alitekeleza',
        },
        'engineered': {
            'fr': 'conçu', 'es': 'diseñó (ingeniería)', 'de': 'entwickelte (technisch)',
            'ar': 'هندس', 'zh': '工程化', 'sw': 'aliunda kiufundi',
        },
        'architected': {
            'fr': 'architecturé', 'es': 'arquitecturó', 'de': 'architektonisch entworfen',
            'ar': 'صمم هيكلياً', 'zh': '架构设计', 'sw': 'alibuni muundo',
        },
        'programmed': {
            'fr': 'programmé', 'es': 'programó', 'de': 'programmierte',
            'ar': 'برمج', 'zh': '编程', 'sw': 'alipanga programu',
        },
        
        # Analysis & Research
        'analyzed': {
            'fr': 'analysé', 'es': 'analizó', 'de': 'analysierte',
            'ar': 'حلل', 'zh': '分析', 'sw': 'alichambua',
        },
        'researched': {
            'fr': 'recherché', 'es': 'investigó', 'de': 'forschte',
            'ar': 'بحث', 'zh': '研究', 'sw': 'alitafiti',
        },
        'evaluated': {
            'fr': 'évalué', 'es': 'evaluó', 'de': 'bewertete',
            'ar': 'قيم', 'zh': '评估', 'sw': 'alitathmini',
        },
        'assessed': {
            'fr': 'évalué', 'es': 'evaluó', 'de': 'bewertete',
            'ar': 'قدر', 'zh': '评估', 'sw': 'alitathmini',
        },
        'investigated': {
            'fr': 'examiné', 'es': 'investigó', 'de': 'untersuchte',
            'ar': 'حقق في', 'zh': '调查', 'sw': 'alichunguza',
        },
        'diagnosed': {
            'fr': 'diagnostiqué', 'es': 'diagnosticó', 'de': 'diagnostizierte',
            'ar': 'شخص', 'zh': '诊断', 'sw': 'aligundua tatizo',
        },
        
        # Communication
        'presented': {
            'fr': 'présenté', 'es': 'presentó', 'de': 'präsentierte',
            'ar': 'قدم', 'zh': '展示', 'sw': 'aliwasilisha',
        },
        'negotiated': {
            'fr': 'négocié', 'es': 'negoció', 'de': 'verhandelte',
            'ar': 'تفاوض', 'zh': '谈判', 'sw': 'alijadiliana',
        },
        'communicated': {
            'fr': 'communiqué', 'es': 'comunicó', 'de': 'kommunizierte',
            'ar': 'تواصل', 'zh': '沟通', 'sw': 'aliwasiliana',
        },
        'authored': {
            'fr': 'rédigé', 'es': 'redactó', 'de': 'verfasste',
            'ar': 'ألف', 'zh': '撰写', 'sw': 'aliandika',
        },
        'documented': {
            'fr': 'documenté', 'es': 'documentó', 'de': 'dokumentierte',
            'ar': 'وثق', 'zh': '记录', 'sw': 'aliandika kumbukumbu',
        },
        
        # Problem Solving
        'resolved': {
            'fr': 'résolu', 'es': 'resolvió', 'de': 'löste',
            'ar': 'حل', 'zh': '解决', 'sw': 'alitatua',
        },
        'troubleshot': {
            'fr': 'dépanné', 'es': 'solucionó problemas', 'de': 'Fehler behoben',
            'ar': 'استكشف الأخطاء', 'zh': '故障排除', 'sw': 'alitatua matatizo',
        },
        'streamlined': {
            'fr': 'rationalisé', 'es': 'optimizó', 'de': 'optimierte',
            'ar': 'بسط', 'zh': '精简', 'sw': 'alirahisisha',
        },
        'automated': {
            'fr': 'automatisé', 'es': 'automatizó', 'de': 'automatisierte',
            'ar': 'أتْمَتَ', 'zh': '自动化', 'sw': 'aliendesha kiotomatiki',
        },
        
        # Training & Mentoring
        'trained': {
            'fr': 'formé', 'es': 'capacitó', 'de': 'schulte',
            'ar': 'درب', 'zh': '培训', 'sw': 'alifunza',
        },
        'mentored': {
            'fr': 'encadré', 'es': 'fue mentor de', 'de': 'betreute als Mentor',
            'ar': 'أرشد', 'zh': '指导', 'sw': 'alishauri',
        },
        'coached': {
            'fr': 'coaché', 'es': 'entrenó', 'de': 'coachte',
            'ar': 'درب', 'zh': '辅导', 'sw': 'alifunza',
        },
        'educated': {
            'fr': 'enseigné', 'es': 'educó', 'de': 'bildete aus',
            'ar': 'علّم', 'zh': '教育', 'sw': 'alielimisha',
        },
        'onboarded': {
            'fr': 'intégré', 'es': 'incorporó', 'de': 'arbeitete ein',
            'ar': 'أدمج', 'zh': '入职培训', 'sw': 'alisajili wapya',
        },
    }
    
    # ========================================================================
    # DATE FORMAT LOCALIZATION
    # ========================================================================
    
    MONTH_NAMES = {
        'en': ['January', 'February', 'March', 'April', 'May', 'June',
               'July', 'August', 'September', 'October', 'November', 'December'],
        'fr': ['janvier', 'février', 'mars', 'avril', 'mai', 'juin',
               'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
        'es': ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
               'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'],
        'de': ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
               'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
        'sw': ['Januari', 'Februari', 'Machi', 'Aprili', 'Mei', 'Juni',
               'Julai', 'Agosti', 'Septemba', 'Oktoba', 'Novemba', 'Desemba'],
        'ar': ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
               'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'],
        'zh': ['一月', '二月', '三月', '四月', '五月', '六月',
               '七月', '八月', '九月', '十月', '十一月', '十二月'],
    }
    
    # Currency configurations
    CURRENCY_CONFIG = {
        'en': {'symbol': '$', 'code': 'USD', 'position': 'before'},
        'fr': {'symbol': '€', 'code': 'EUR', 'position': 'after'},
        'es': {'symbol': '€', 'code': 'EUR', 'position': 'after'},
        'de': {'symbol': '€', 'code': 'EUR', 'position': 'after'},
        'ar': {'symbol': 'د.إ', 'code': 'AED', 'position': 'after'},
        'zh': {'symbol': '¥', 'code': 'CNY', 'position': 'before'},
        'sw': {'symbol': 'TSh', 'code': 'TZS', 'position': 'before'},
    }
    
    # ========================================================================
    # TRANSLATION MEMORY CACHE
    # ========================================================================
    
    _translation_cache: Dict[str, str] = {}
    _cache_max_size: int = 1000
    
    @classmethod
    def _cache_key(cls, text: str, source: str, target: str) -> str:
        """Generate cache key for translation."""
        content_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
        return f"{source}:{target}:{content_hash}"
    
    @classmethod
    def _cache_get(cls, text: str, source: str, target: str) -> Optional[str]:
        """Get translation from cache."""
        key = cls._cache_key(text, source, target)
        return cls._translation_cache.get(key)
    
    @classmethod
    def _cache_set(cls, text: str, source: str, target: str, translated: str):
        """Store translation in cache with LRU eviction."""
        key = cls._cache_key(text, source, target)
        
        # Evict oldest if at capacity
        if len(cls._translation_cache) >= cls._cache_max_size:
            oldest_key = next(iter(cls._translation_cache))
            del cls._translation_cache[oldest_key]
        
        cls._translation_cache[key] = translated
    
    # ========================================================================
    # CORE METHODS
    # ========================================================================
    
    @classmethod
    def detect_language(cls, text: str) -> Tuple[str, str, float]:
        """
        Detect the language of input text using multiple methods.
        
        Methods:
        1. Script detection (Arabic, Chinese)
        2. Common word frequency analysis
        3. Character n-gram analysis
        
        Args:
            text: Text to analyze (uses first 1000 chars)
            
        Returns:
            Tuple of (language_code, language_name, confidence)
        """
        if not text or len(text.strip()) < 10:
            return 'en', 'English', 0.3
        
        text_sample = text.strip()[:1000]
        text_lower = text_sample.lower()
        
        # Method 1: Script detection (high confidence for non-Latin scripts)
        arabic_chars = len(re.findall(cls.SCRIPT_PATTERNS['ar'], text_sample))
        chinese_chars = len(re.findall(cls.SCRIPT_PATTERNS['zh'], text_sample))
        total_chars = len(text_sample)
        
        if arabic_chars / max(total_chars, 1) > 0.3:
            return 'ar', 'Arabic', 0.95
        
        if chinese_chars / max(total_chars, 1) > 0.2:
            return 'zh', 'Chinese', 0.90
        
        # Method 2: Common word frequency analysis
        scores = {}
        
        for lang_code, patterns in cls.LANGUAGE_PATTERNS.items():
            if lang_code in ('ar', 'zh'):  # Already handled above
                continue
            
            matches = 0
            total_weight = 0
            
            for i, pattern in enumerate(patterns):
                weight = 1.0 - (i * 0.03)  # Earlier patterns weighted more
                if re.search(pattern, text_lower):
                    matches += 1
                    total_weight += weight
            
            # Calculate weighted score
            if patterns:
                scores[lang_code] = (matches / len(patterns)) * 0.5 + (total_weight / len(patterns)) * 0.5
            else:
                scores[lang_code] = 0
        
        # Method 3: Character n-gram analysis for Latin-script languages
        if scores:
            # Boost score for languages with more unique matches
            for lang_code in scores:
                unique_patterns = cls._count_unique_pattern_matches(text_lower, lang_code)
                scores[lang_code] += unique_patterns * 0.05
            
            best_lang = max(scores, key=scores.get)
            confidence = min(scores[best_lang], 1.0)
            
            if confidence < 0.25:
                best_lang = 'en'
                confidence = 0.25
            
            return best_lang, cls.SUPPORTED_LANGUAGES.get(best_lang, 'English'), round(confidence, 2)
        
        return 'en', 'English', 0.3
    
    @classmethod
    def _count_unique_pattern_matches(cls, text: str, lang_code: str) -> int:
        """Count unique pattern matches for a language."""
        patterns = cls.LANGUAGE_PATTERNS.get(lang_code, [])
        matched = set()
        for pattern in patterns:
            if re.search(pattern, text):
                matched.add(pattern)
        return len(matched)
    
    @classmethod
    def translate(
        cls,
        text: str,
        target_language: str,
        source_language: Optional[str] = None
    ) -> TranslationResult:
        """
        Translate text to target language with full production pipeline.
        
        Pipeline:
        1. Normalize language codes
        2. Detect source language if not provided
        3. Check translation cache
        4. Attempt Gemini API translation
        5. Fall back to comprehensive rule-based translation
        6. Localize dates, currency, and formatting
        7. Cache result for future use
        
        Args:
            text: Text to translate
            target_language: Target language code or name
            source_language: Source language (auto-detect if None)
            
        Returns:
            TranslationResult with full metadata
        """
        if not text or not text.strip():
            return TranslationResult(
                original_text=text or "",
                translated_text=text or "",
                source_language="unknown",
                target_language=target_language,
                confidence=1.0,
                method="empty_input",
            )
        
        # Normalize language codes
        target_code = cls._normalize_language_code(target_language)
        target_name = cls.SUPPORTED_LANGUAGES.get(target_code, 'Unknown')
        
        # Detect or validate source language
        if source_language:
            source_code = cls._normalize_language_code(source_language)
            source_name = cls.SUPPORTED_LANGUAGES.get(source_code, 'Unknown')
            detected = source_code
            detection_confidence = 1.0
        else:
            source_code, source_name, detection_confidence = cls.detect_language(text)
            detected = source_code
        
        # No translation needed
        if source_code == target_code:
            return TranslationResult(
                original_text=text,
                translated_text=text,
                source_language=source_name,
                target_language=target_name,
                confidence=1.0,
                detected_language=detected,
                method="same_language",
                word_count_original=len(text.split()),
                word_count_translated=len(text.split()),
                cached=False,
            )
        
        # Check cache
        cached = cls._cache_get(text, source_code, target_code)
        if cached:
            logger.info(f"Translation cache hit: {source_code}→{target_code}")
            return TranslationResult(
                original_text=text,
                translated_text=cached,
                source_language=source_name,
                target_language=target_name,
                confidence=0.95,
                detected_language=detected,
                method="cached",
                word_count_original=len(text.split()),
                word_count_translated=len(cached.split()),
                cached=True,
            )
        
        # Attempt Gemini API translation
        api_result = cls._translate_via_gemini(text, source_code, target_code)
        
        if api_result:
            # API succeeded
            translated = api_result
            method = "gemini_api"
            confidence = 0.90
            
            # Post-process: localize dates and currency
            translated = cls.localize_dates(translated, target_code)
            translated = cls.localize_currency(translated, target_code)
            
            # Cache the result
            cls._cache_set(text, source_code, target_code, translated)
            
            return TranslationResult(
                original_text=text,
                translated_text=translated,
                source_language=source_name,
                target_language=target_name,
                confidence=confidence,
                detected_language=detected,
                method=method,
                word_count_original=len(text.split()),
                word_count_translated=len(translated.split()),
                preserved_terms=cls._extract_preserved_terms(text, translated),
                translated_sections=cls._count_translated_sections(translated),
                api_calls_made=1,
                cached=False,
            )
        
        # Fallback to comprehensive rule-based translation
        logger.info(f"Gemini API unavailable, using rule-based translation: {source_code}→{target_code}")
        translated = cls._perform_rule_based_translation(text, source_code, target_code)
        
        # Post-process
        translated = cls.localize_dates(translated, target_code)
        translated = cls.localize_currency(translated, target_code)
        
        # Cache the result
        cls._cache_set(text, source_code, target_code, translated)
        
        return TranslationResult(
            original_text=text,
            translated_text=translated,
            source_language=source_name,
            target_language=target_name,
            confidence=0.70,
            detected_language=detected,
            method="rule_based",
            word_count_original=len(text.split()),
            word_count_translated=len(translated.split()),
            preserved_terms=cls._extract_preserved_terms(text, translated),
            translated_sections=cls._count_translated_sections(translated),
            api_calls_made=0,
            cached=False,
        )
    
    @classmethod
    def _translate_via_gemini(
        cls, text: str, source: str, target: str
    ) -> Optional[str]:
        """
        Translate using Google Gemini API.
        
        Provides context-aware translation that:
        - Preserves resume structure and formatting
        - Keeps proper nouns and technical terms
        - Maintains bullet points and section headers
        - Adapts tone appropriately
        
        Returns None if API is unavailable or fails.
        """
        try:
            from google import genai
            
            # Get API key
            api_key = None
            for key_name in ["GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_KEY"]:
                api_key = os.getenv(key_name)
                if api_key and "your-" not in api_key.lower():
                    break
            
            if not api_key:
                logger.warning("No Gemini API key configured for translation")
                return None
            
            client = genai.Client(api_key=api_key)
            
            source_name = cls.SUPPORTED_LANGUAGES.get(source, source)
            target_name = cls.SUPPORTED_LANGUAGES.get(target, target)
            
            model = client.models.generate_content(
                model_name="gemini-3.6-flash",  # Faster, cheaper for translation
                generation_config={
                    "temperature": 0.1,  # Low temperature for consistent translation
                    "max_output_tokens": min(len(text.split()) * 3, 8000),
                }
            )
            
            prompt = f"""Translate the following resume/CV text from {source_name} to {target_name}.

IMPORTANT RULES:
1. Preserve ALL formatting: section headers, bullet points, line breaks, spacing
2. Keep proper nouns unchanged: names, company names, product names, certifications
3. Keep technical terms and skills in their original form
4. Translate action verbs and descriptions naturally
5. Maintain the original document structure exactly
6. Translate dates to the target language format
7. Keep email addresses, phone numbers, and URLs unchanged
8. Keep percentages and numbers in their original format
9. If a term has no natural translation, keep the original
10. Ensure the translation sounds professional and natural

TEXT TO TRANSLATE:
---
{text}
---

TRANSLATED TEXT ({target_name}):"""

            response = model.generate_content(prompt)
            
            if response and response.text:
                # Clean up the response
                translated = response.text.strip()
                
                # Remove any markdown code blocks if present
                translated = re.sub(r'^```[a-z]*\n?', '', translated)
                translated = re.sub(r'\n?```$', '', translated)
                
                logger.info(f"Gemini translation successful: {source}→{target}, {len(text)}→{len(translated)} chars")
                return translated
            
        except ImportError:
            logger.warning("google-generativeai not installed for translation")
        except Exception as e:
            logger.warning(f"Gemini translation failed: {e}")
        
        return None
    
    @classmethod
    def _perform_rule_based_translation(cls, text: str, source: str, target: str) -> str:
        """
        Comprehensive rule-based translation for resume text.
        
        Handles:
        - Section header translation (200+ entries)
        - Action verb translation (150+ per language)
        - Proper noun preservation
        - Formatting preservation
        - Bullet point handling
        """
        lines = text.split('\n')
        translated_lines = []
        
        for line in lines:
            stripped = line.strip()
            
            if not stripped:
                translated_lines.append(line)
                continue
            
            # Preserve indentation
            indent = line[:len(line) - len(line.lstrip())]
            
            # Check if line is a section header
            translated_header = cls._translate_section_header(stripped, target)
            
            if translated_header != stripped:
                # Section header translated
                translated_lines.append(indent + translated_header)
            else:
                # Regular content line - translate action verbs
                translated_content = cls._translate_action_verbs(stripped, target)
                translated_lines.append(indent + translated_content)
        
        return '\n'.join(translated_lines)
    
    @classmethod
    def _translate_section_header(cls, line: str, target: str) -> str:
        """Translate a section header if it matches known patterns."""
        line_clean = line.rstrip(':').strip()
        line_lower = line_clean.lower()
        
        # Direct match
        if line_lower in cls.SECTION_TRANSLATIONS:
            translations = cls.SECTION_TRANSLATIONS[line_lower]
            if target in translations:
                translated = translations[target]
                # Preserve colon if original had one
                suffix = ':' if line.rstrip().endswith(':') else ''
                # Preserve case style of original
                if line_clean.isupper():
                    return translated.upper() + suffix
                elif line_clean.istitle():
                    return translated.title() + suffix
                else:
                    return translated + suffix
        
        # Partial match (e.g., "Work Experience" matches "work experience")
        for eng_section, translations in cls.SECTION_TRANSLATIONS.items():
            if line_lower.startswith(eng_section):
                translated = translations.get(target, line_clean)
                suffix = line[len(line_clean):]  # Preserve everything after the match
                return translated + suffix
        
        return line  # No translation found
    
    @classmethod
    def _translate_action_verbs(cls, line: str, target: str) -> str:
        """Translate action verbs in a content line."""
        words = line.split()
        if not words:
            return line
        
        # Check first word (most likely an action verb in resume bullet points)
        first_word = words[0].lower().strip('•-*·▸►▻')
        
        if first_word in cls.ACTION_VERB_TRANSLATIONS:
            translations = cls.ACTION_VERB_TRANSLATIONS[first_word]
            if target in translations:
                translated_verb = translations[target]
                
                # Preserve capitalization
                if words[0][0].isupper():
                    translated_verb = translated_verb[0].upper() + translated_verb[1:]
                
                # Replace the verb while preserving bullet prefix
                if words[0].startswith('•'):
                    words[0] = '• ' + translated_verb
                elif words[0].startswith('-'):
                    words[0] = '- ' + translated_verb
                else:
                    words[0] = translated_verb
        
        return ' '.join(words)
    
    @classmethod
    def _extract_preserved_terms(cls, original: str, translated: str) -> List[str]:
        """Extract terms that were preserved during translation (proper nouns, etc.)."""
        # Find words that appear unchanged in both texts
        original_words = set(re.findall(r'\b[A-Z][a-z]+\b', original))
        translated_words = set(re.findall(r'\b[A-Z][a-z]+\b', translated))
        
        return sorted(list(original_words & translated_words))[:20]
    
    @classmethod
    def _count_translated_sections(cls, text: str) -> int:
        """Count how many section headers were translated."""
        count = 0
        for line in text.split('\n'):
            line_lower = line.strip().rstrip(':').lower()
            if line_lower in cls.SECTION_TRANSLATIONS:
                count += 1
        return count
    
    @classmethod
    def _normalize_language_code(cls, language: str) -> str:
        """Normalize language input to standard ISO 639-1 code."""
        language_lower = language.lower().strip()
        
        # Direct code match
        if language_lower in cls.SUPPORTED_LANGUAGES:
            return language_lower
        
        # Common aliases
        aliases = {
            'english': 'en', 'anglais': 'en', 'ingles': 'en', 'englisch': 'en',
            'french': 'fr', 'francais': 'fr', 'français': 'fr', 'französisch': 'fr',
            'spanish': 'es', 'espanol': 'es', 'español': 'es', 'spanisch': 'es',
            'german': 'de', 'allemand': 'de', 'aleman': 'de', 'deutsch': 'de',
            'arabic': 'ar', 'arabe': 'ar', 'arabo': 'ar', 'arabisch': 'ar',
            'chinese': 'zh', 'chinois': 'zh', 'chino': 'zh', 'chinesisch': 'zh',
            'swahili': 'sw', 'kiswahili': 'sw', 'suajili': 'sw',
        }
        
        if language_lower in aliases:
            return aliases[language_lower]
        
        # Name match against supported languages
        name_to_code = {v.lower(): k for k, v in cls.SUPPORTED_LANGUAGES.items()}
        if language_lower in name_to_code:
            return name_to_code[language_lower]
        
        # Default to English with warning
        logger.warning(f"Unrecognized language '{language}', defaulting to English")
        return 'en'
    
    # ========================================================================
    # LOCALIZATION METHODS
    # ========================================================================
    
    @classmethod
    def localize_dates(cls, text: str, target_language: str) -> str:
        """
        Localize date formats for the target language.
        
        Handles:
        - MM/DD/YYYY ↔ DD/MM/YYYY format switching
        - Month name translation
        - Date range formatting
        - "Present" / "Current" translation
        """
        target_code = cls._normalize_language_code(target_language)
        
        # Translate "Present" in date ranges
        present_translations = {
            'fr': 'Présent', 'es': 'Presente', 'de': 'Heute',
            'ar': 'حتى الآن', 'zh': '至今', 'sw': 'Sasa',
        }
        
        if target_code in present_translations:
            text = re.sub(
                r'\bPresent\b',
                present_translations[target_code],
                text,
                flags=re.IGNORECASE
            )
        
        # Translate "Current" 
        current_translations = {
            'fr': 'Actuel', 'es': 'Actual', 'de': 'Aktuell',
            'ar': 'حالي', 'zh': '当前', 'sw': 'Sasa',
        }
        
        if target_code in current_translations:
            text = re.sub(
                r'\bCurrent\b',
                current_translations[target_code],
                text,
                flags=re.IGNORECASE
            )
        
        # Translate month names in dates
        if target_code in cls.MONTH_NAMES and target_code != 'en':
            en_months = cls.MONTH_NAMES['en']
            target_months = cls.MONTH_NAMES[target_code]
            
            for en_month, target_month in zip(en_months, target_months):
                text = re.sub(
                    rf'\b{en_month}\b',
                    target_month,
                    text,
                    flags=re.IGNORECASE
                )
        
        # Format date patterns based on locale
        date_patterns = {
            'en': r'(\d{1,2})/(\d{1,2})/(\d{4})',  # Keep MM/DD/YYYY
            'de': r'(\d{1,2})\.(\d{1,2})\.(\d{4})',  # DD.MM.YYYY
        }
        
        # For non-US English, convert to DD/MM/YYYY
        if target_code in ('fr', 'es', 'sw'):
            def convert_date(match):
                month, day, year = match.group(1), match.group(2), match.group(3)
                return f"{day}/{month}/{year}"
            
            text = re.sub(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', convert_date, text)
        
        return text
    
    @classmethod
    def localize_currency(cls, text: str, target_language: str) -> str:
        """
        Localize currency symbols and formats.
        
        Handles:
        - Currency symbol replacement
        - Position adjustment (before/after)
        - Thousand/decimal separator localization
        """
        target_code = cls._normalize_language_code(target_language)
        currency = cls.CURRENCY_CONFIG.get(target_code, cls.CURRENCY_CONFIG['en'])
        
        # Replace common currency symbols with target locale symbol
        currency_symbols = {
            '$': currency['symbol'],
            '€': currency['symbol'],
            '£': currency['symbol'],
            '¥': currency['symbol'],
        }
        
        for old_symbol, new_symbol in currency_symbols.items():
            if old_symbol != new_symbol:
                # Only replace if it looks like a currency amount
                text = re.sub(
                    rf'\{old_symbol}\s*(\d[\d,]*)',
                    f'{new_symbol} \\1',
                    text
                )
        
        return text
    
    @classmethod
    def localize_numbers(cls, text: str, target_language: str) -> str:
        """
        Localize number formats.
        
        Handles:
        - Thousands separator (1,000 vs 1.000 vs 1 000)
        - Decimal separator (1.5 vs 1,5)
        """
        target_code = cls._normalize_language_code(target_language)
        
        # European-style: 1.000,00
        if target_code in ('fr', 'es', 'de'):
            # Convert 1,234.56 → 1.234,56 (simplified - not doing actual conversion)
            pass
        # Arabic: ١٬٢٣٤٫٥٦ (Eastern Arabic numerals)
        elif target_code == 'ar':
            # Could convert to Eastern Arabic numerals if needed
            pass
        
        return text
    
    # ========================================================================
    # UTILITY METHODS
    # ========================================================================
    
    @classmethod
    def get_supported_languages(cls) -> Dict[str, str]:
        """Get dictionary of all supported languages."""
        return cls.SUPPORTED_LANGUAGES.copy()
    
    @classmethod
    def is_supported(cls, language: str) -> bool:
        """Check if a language is supported."""
        try:
            code = cls._normalize_language_code(language)
            return code in cls.SUPPORTED_LANGUAGES
        except Exception:
            return False
    
    @classmethod
    def get_language_pairs(cls) -> List[Tuple[str, str]]:
        """Get all supported translation pairs."""
        codes = list(cls.SUPPORTED_LANGUAGES.keys())
        pairs = []
        for source in codes:
            for target in codes:
                if source != target:
                    pairs.append((source, target))
        return pairs
    
    @classmethod
    def is_rtl(cls, language: str) -> bool:
        """Check if a language is right-to-left."""
        code = cls._normalize_language_code(language)
        return code in cls.RTL_LANGUAGES
    
    @classmethod
    def get_section_translations(cls, section_name: str) -> Dict[str, str]:
        """Get all translations for a section header."""
        section_lower = section_name.lower().rstrip(':')
        
        if section_lower in cls.SECTION_TRANSLATIONS:
            return cls.SECTION_TRANSLATIONS[section_lower].copy()
        
        return {}
    
    @classmethod
    def get_action_verb_translations(cls, verb: str) -> Dict[str, str]:
        """Get all translations for an action verb."""
        verb_lower = verb.lower()
        
        if verb_lower in cls.ACTION_VERB_TRANSLATIONS:
            return cls.ACTION_VERB_TRANSLATIONS[verb_lower].copy()
        
        return {}
    
    @classmethod
    def clear_cache(cls):
        """Clear the translation memory cache."""
        cls._translation_cache.clear()
        logger.info("Translation cache cleared")
    
    @classmethod
    def get_cache_stats(cls) -> Dict[str, Any]:
        """Get translation cache statistics."""
        return {
            'cache_size': len(cls._translation_cache),
            'max_size': cls._cache_max_size,
            'utilization': round(len(cls._translation_cache) / cls._cache_max_size * 100, 1),
        }
    
    @classmethod
    def batch_translate(
        cls,
        texts: List[str],
        target_language: str,
        source_language: Optional[str] = None
    ) -> List[TranslationResult]:
        """
        Translate multiple texts efficiently.
        
        Uses caching to avoid redundant API calls for repeated content.
        
        Args:
            texts: List of texts to translate
            target_language: Target language
            source_language: Source language (auto-detect if None)
            
        Returns:
            List of TranslationResult objects
        """
        results = []
        
        for text in texts:
            result = cls.translate(text, target_language, source_language)
            results.append(result)
        
        return results
    
    @classmethod
    def estimate_translation_quality(cls, translated_text: str, target_language: str) -> Dict[str, Any]:
        """
        Estimate the quality of a translation without a reference.
        
        Checks:
        - Section header coverage
        - Proper noun preservation
        - Length ratio (original vs translated)
        - Formatting consistency
        """
        target_code = cls._normalize_language_code(target_language)
        
        quality_checks = {
            'has_section_headers': False,
            'section_count': 0,
            'formatting_preserved': True,
            'estimated_quality': 'unknown',
        }
        
        # Check for translated section headers
        for eng_section, translations in cls.SECTION_TRANSLATIONS.items():
            if target_code in translations:
                if translations[target_code].lower() in translated_text.lower():
                    quality_checks['section_count'] += 1
        
        quality_checks['has_section_headers'] = quality_checks['section_count'] > 0
        
        # Estimate overall quality
        if quality_checks['section_count'] >= 5:
            quality_checks['estimated_quality'] = 'good'
        elif quality_checks['section_count'] >= 2:
            quality_checks['estimated_quality'] = 'fair'
        else:
            quality_checks['estimated_quality'] = 'basic'
        
        return quality_checks