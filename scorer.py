"""
Simple resume scoring logic without external dependencies.
"""
import re


def extract_keywords(text: str) -> set:
    """
    Extract keywords from text by:
    - Converting to lowercase
    - Splitting by whitespace
    - Deduplicating
    """
    if not text:
        return set()
    
    words = text.lower().split()
    # Remove common stop words and short words
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'was', 'are', 'be', 'been', 'were'}
    keywords = {word.strip('.,!?;:()[]{}') for word in words if len(word) > 2 and word not in stop_words}
    return keywords


def extract_required_skills(job_description: str) -> list:
    """
    Extract required skills from job description.
    Only extracts from sentences containing key phrases.
    
    Returns:
        List of clean, deduplicated required skills
    """
    if not job_description:
        return []
    
    # Stop words to remove
    stop_words = {
        "is", "with", "and", "or", "the", "a", "an",
        "required", "skills", "must", "have",
        "experience", "proficient", "in", "plus",
        "years", "year"
    }
    
    # Common job-title words to remove
    job_titles = {
        "engineer", "developer", "senior", "junior", "software"
    }
    
    required_skills = set()
    
    # Key phrases to look for
    key_phrases = [
        "required",
        "must have",
        "proficient in",
        "experience with"
    ]
    
    # Split job description into sentences
    sentences = re.split(r'[.!?\n]+', job_description)
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        
        # Check if sentence contains any key phrase
        contains_key_phrase = any(phrase in sentence_lower for phrase in key_phrases)
        
        if contains_key_phrase:
            # Extract comma-separated terms from this sentence
            # First, remove the key phrases themselves
            cleaned_sentence = sentence_lower
            for phrase in key_phrases:
                cleaned_sentence = cleaned_sentence.replace(phrase, '')
            
            # Split by commas and other delimiters
            terms = re.split(r'[,;/]', cleaned_sentence)
            
            for term in terms:
                # Clean the term
                term = term.strip()
                
                # Split multi-word terms and process each word
                words = term.split()
                
                for word in words:
                    # Remove punctuation
                    word = word.strip('.,!?;:()[]{}\'\"')
                    
                    # Apply filters
                    if (len(word) >= 3 and 
                        word not in stop_words and 
                        word not in job_titles):
                        required_skills.add(word)
    
    return sorted(list(required_skills))


def extract_mandatory_requirements(job_description: str) -> dict:
    """
    Extract mandatory requirements from job description.
    Looks for skills and years of experience marked as mandatory/required.
    
    Returns:
        Dictionary with mandatory_skills list and mandatory_years number (or None)
    """
    if not job_description:
        return {"mandatory_skills": [], "mandatory_years": None}
    
    mandatory_skills = set()
    mandatory_years = None
    
    # Phrases indicating mandatory requirements
    mandatory_phrases = [
        "must have",
        "mandatory",
        "minimum",
        "required"
    ]
    
    # Split into sentences
    sentences = re.split(r'[.!?\n]+', job_description)
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        
        # Check if sentence contains mandatory phrase
        is_mandatory = any(phrase in sentence_lower for phrase in mandatory_phrases)
        
        if is_mandatory:
            # Extract years of experience
            years_match = re.search(r'(\d+)\+?\s*(years|yrs)', sentence_lower)
            if years_match and mandatory_years is None:
                mandatory_years = int(years_match.group(1))
            
            # Extract skills (comma-separated terms)
            # Remove the mandatory phrases first
            cleaned = sentence_lower
            for phrase in mandatory_phrases:
                cleaned = cleaned.replace(phrase, '')
            
            # Split by delimiters
            terms = re.split(r'[,;/]', cleaned)
            
            # Stop words to filter
            stop_words = {
                "is", "with", "and", "or", "the", "a", "an",
                "skills", "experience", "in", "plus", "of"
            }
            
            for term in terms:
                words = term.split()
                for word in words:
                    word = word.strip('.,!?;:()[]{}\'\"-')
                    # Keep technical terms that are 3+ chars and not stop words
                    if len(word) >= 3 and word not in stop_words:
                        # Filter out common non-skill words
                        if word not in ['engineer', 'developer', 'senior', 'junior', 'software', 'years', 'yrs', 'year']:
                            mandatory_skills.add(word)
    
    return {
        "mandatory_skills": sorted(list(mandatory_skills)),
        "mandatory_years": mandatory_years
    }


def validate_mandatory(resume_text: str, mandatory_requirements: dict) -> dict:
    """
    Validate if resume meets mandatory requirements.
    
    Args:
        resume_text: The candidate's resume
        mandatory_requirements: Dict with mandatory_skills and mandatory_years
    
    Returns:
        Dictionary with passed (bool) and reasons (list of rejection reasons)
    """
    passed = True
    reasons = []
    
    resume_lower = resume_text.lower()
    
    # Check mandatory skills
    mandatory_skills = mandatory_requirements.get("mandatory_skills", [])
    missing_skills = []
    
    for skill in mandatory_skills:
        if skill.lower() not in resume_lower:
            missing_skills.append(skill)
    
    if missing_skills:
        passed = False
        reasons.append(f"Missing mandatory skills: {', '.join(missing_skills)}")
    
    # Check mandatory years of experience
    mandatory_years = mandatory_requirements.get("mandatory_years")
    
    if mandatory_years is not None:
        # Extract years from resume
        resume_years_matches = re.findall(r'(\d+)\+?\s*(years|yrs)', resume_lower)
        
        if resume_years_matches:
            # Get the highest years mentioned in resume
            resume_years = max(int(match[0]) for match in resume_years_matches)
            
            if resume_years < mandatory_years:
                passed = False
                reasons.append(f"Insufficient experience: {resume_years} years (required: {mandatory_years}+ years)")
        else:
            # No years mentioned in resume
            passed = False
            reasons.append(f"No experience mentioned (required: {mandatory_years}+ years)")
    
    return {
        "passed": passed,
        "reasons": reasons
    }


def calculate_required_skill_coverage(resume_text: str, required_skills: list) -> tuple:
    """
    Calculate how many required skills are covered in the resume.
    
    Returns:
        Tuple of (coverage_percentage, matched_skills_count, total_required_count)
    """
    if not required_skills:
        return 0.0, 0, 0
    
    resume_lower = resume_text.lower()
    matched_count = 0
    
    for skill in required_skills:
        if skill.lower() in resume_lower:
            matched_count += 1
    
    coverage = (matched_count / len(required_skills)) * 100
    return round(coverage, 2), matched_count, len(required_skills)


def calculate_general_skill_score(resume_keywords: set, job_keywords: set) -> float:
    """
    Calculate general skill match score based on keyword overlap.
    Returns percentage of job keywords found in resume.
    """
    if not job_keywords:
        return 0.0
    
    matched_keywords = resume_keywords.intersection(job_keywords)
    score = (len(matched_keywords) / len(job_keywords)) * 100
    return round(score, 2)


def calculate_title_score(resume_text: str, job_description: str) -> float:
    """
    Calculate title match score using basic substring matching.
    Looks for common job titles in both texts.
    """
    common_titles = [
        'engineer', 'developer', 'manager', 'analyst', 'designer',
        'scientist', 'consultant', 'specialist', 'architect', 'lead',
        'senior', 'junior', 'principal', 'director', 'associate'
    ]
    
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    
    matches = 0
    for title in common_titles:
        if title in resume_lower and title in job_lower:
            matches += 1
    
    # Score based on how many common titles are found
    if matches > 0:
        score = min(matches * 20, 100)  # Cap at 100
    else:
        score = 0.0
    
    return float(score)


def detect_quantified_impact(resume_text: str) -> float:
    """
    Detect quantified impact in resume with production context awareness.
    CALIBRATED: Non-production impact capped at 60. High scores (80-100) require production context.
    
    Returns:
        Score from 0-100 based on impact indicators and context
    """
    if not resume_text:
        return 0.0
    
    resume_lower = resume_text.lower()
    
    # Check for digits or percentages
    has_numbers = bool(re.search(r'\d', resume_text))
    has_percentage = '%' in resume_text
    has_quantification = has_numbers or has_percentage
    
    # Production context indicators - signals real business impact
    production_indicators = [
        "production", "users", "customers", "revenue", "million", "billion",
        "business", "company", "enterprise", "deployed", "live", "operational"
    ]
    
    # Non-production context indicators - academic/side projects
    non_production_indicators = [
        "hackathon", "project", "academic", "university", "college",
        "simulation", "simulated", "prototype", "proof of concept", "poc",
        "competition", "ideathon", "won", "winner", "award"
    ]
    
    # Impact verbs to look for
    impact_verbs = [
        "increased", "reduced", "improved", "optimized",
        "scaled", "achieved", "delivered"
    ]
    
    # Check for impact verbs
    has_impact_verbs = any(verb in resume_lower for verb in impact_verbs)
    
    # Check production vs non-production context
    has_production_context = any(indicator in resume_lower for indicator in production_indicators)
    has_non_production_context = any(indicator in resume_lower for indicator in non_production_indicators)
    
    # Count quantified achievements (diminishing returns)
    # Find all instances of numbers followed by impact verbs
    impact_patterns = [
        r'\d+%.*?(increased|reduced|improved|optimized|scaled|achieved)',
        r'(increased|reduced|improved|optimized|scaled|achieved).*?\d+%',
        r'\d+\s*(million|billion|thousand)',
        r'\$\d+'
    ]
    
    achievement_count = 0
    for pattern in impact_patterns:
        matches = re.findall(pattern, resume_lower, re.IGNORECASE)
        achievement_count += len(matches)
    
    # Base scoring logic
    if not has_quantification:
        return 0.0
    
    # Has numbers but no impact verbs = partial credit
    if not has_impact_verbs:
        base_score = 30.0
    else:
        # Has both numbers and impact verbs
        base_score = 70.0
        
        # Apply diminishing returns for multiple achievements
        # First achievement = full weight
        # Each additional = 50% weight
        if achievement_count > 1:
            additional_bonus = min((achievement_count - 1) * 5, 15)  # Max +15 for multiple
            base_score += additional_bonus
    
    # Apply context caps and bonuses
    if has_production_context and not has_non_production_context:
        # Pure production context - can reach 80-100 range
        # Check for elite production signals
        elite_signals = [
            "million", "billion", "revenue", "$"
        ]
        has_elite_signals = any(signal in resume_lower for signal in elite_signals)
        
        if has_elite_signals and achievement_count >= 2:
            # Top tier: multiple production metrics with scale
            return min(base_score * 1.2, 100.0)
        else:
            # Good production impact but not elite
            return min(base_score * 1.1, 85.0)
    
    elif has_non_production_context:
        # Academic/hackathon/simulation context - cap at 60
        return min(base_score * 0.85, 60.0)
    
    else:
        # Ambiguous context - moderate cap
        return min(base_score, 75.0)


def detect_scale(resume_text: str) -> float:
    """
    Detect evidence of working at scale.
    Split into two dimensions: magnitude and system complexity.
    CALIBRATED: Elite resumes need both big numbers AND complex systems.
    
    Returns:
        Score from 0-100 based on scale indicators
    """
    if not resume_text:
        return 0.0
    
    resume_lower = resume_text.lower()
    
    # DIMENSION 1: Magnitude Score (0-50 points)
    # Based purely on numbers mentioned
    magnitude_score = 0
    numbers = re.findall(r'\d+', resume_text)
    valid_numbers = [int(num) for num in numbers if num.isdigit()]
    
    if valid_numbers:
        max_number = max(valid_numbers)
        if max_number >= 1000000000:  # 1B+
            magnitude_score = 50
        elif max_number >= 100000000:  # 100M+
            magnitude_score = 40
        elif max_number >= 10000000:  # 10M+
            magnitude_score = 30
        elif max_number >= 1000000:  # 1M+
            magnitude_score = 20
        elif max_number >= 100000:  # 100K+
            magnitude_score = 10
    
    # DIMENSION 2: System Complexity Score (0-50 points)
    # Based on advanced system architecture keywords
    complexity_keywords = [
        "distributed",
        "multi-region",
        "high availability",
        "sharding",
        "partitioning",
        "replication",
        "load balancing",
        "caching layer"
    ]
    
    matches = sum(1 for keyword in complexity_keywords if keyword in resume_lower)
    
    # Each keyword worth ~6.25 points (8 keywords = 50 points)
    complexity_score = min((matches / len(complexity_keywords)) * 50, 50)
    
    # COMBINED SCALE SCORE: 60% magnitude, 40% complexity
    scale_score = (magnitude_score * 0.6) + (complexity_score * 0.4)
    
    return round(scale_score, 2)


def detect_technical_depth(resume_text: str) -> float:
    """
    Detect technical depth and sophistication using concept clusters.
    Groups related keywords under broader engineering concepts.
    EXPANDED: Now includes project-level concepts for early-career + architecture for elite.
    ANTI-STUFFING: Requires meaningful context for concept matching.
    CALIBRATED: Require multiple concepts for high scores.
    
    Returns:
        Score from 0-100 based on technical depth indicators
    """
    if not resume_text:
        return 0.0
    
    resume_lower = resume_text.lower()
    
    # Concept clusters - PROJECT-LEVEL (accessible for early-career)
    project_concepts = {
        "api_design": [
            "api design", "api development", "rest api", "restful",
            "graphql", "api endpoints", "api integration"
        ],
        "authentication": [
            "authentication", "auth", "authorization", "oauth",
            "jwt", "session management", "security", "login system"
        ],
        "ml_integration": [
            "machine learning", "ml model", "ai model", "neural network",
            "deep learning", "model training", "model deployment", "ml integration"
        ],
        "deployment": [
            "deployment", "ci/cd", "pipeline", "continuous integration",
            "continuous deployment", "devops", "automated deployment"
        ],
        "performance": [
            "performance optimization", "optimization", "optimized performance",
            "response time", "latency", "throughput", "efficiency"
        ],
        "backend_engineering": [
            "backend", "backend development", "server-side", "backend engineering",
            "backend systems", "api backend", "backend infrastructure"
        ]
    }
    
    # Concept clusters - ARCHITECTURE-LEVEL (for elite separation)
    architecture_concepts = {
        "system_design": [
            "system design", "design patterns", "architecture design",
            "software design"
        ],
        "distributed_systems": [
            "distributed systems", "distributed computing", "microservices",
            "service mesh", "service-oriented", "distributed architecture"
        ],
        "architecture": [
            "architecture", "architectural", "architect",
            "infrastructure", "system architecture", "software architecture"
        ],
        "scalability": [
            "scalability", "scalable", "scaling",
            "horizontal scaling", "vertical scaling", "auto-scaling",
            "elastic", "elasticity"
        ],
        "concurrency": [
            "concurrency", "concurrent", "parallel", "parallelism",
            "multithreading", "multi-threading", "async", "asynchronous",
            "asyncio", "threading"
        ],
        "data_pipelines": [
            "data pipelines", "data pipeline", "etl", "data processing",
            "stream processing", "batch processing", "data engineering",
            "real-time processing"
        ]
    }
    
    # Combine all concept clusters
    all_concepts = {**project_concepts, **architecture_concepts}
    
    # Context indicators - keywords should appear near these ACTION/ACHIEVEMENT words
    # NOT just any word - must show active use of the technology
    action_verbs = [
        "built", "designed", "implemented", "developed", "created",
        "architected", "led", "managed", "optimized", "improved",
        "scaled", "deployed", "maintained", "engineered", "established",
        "reduced", "increased", "achieved", "delivered"
    ]
    
    context_phrases = [
        "experience with", "worked on", "expertise in", "familiar with",
        "using", "worked with", "built with", "designed using"
    ]
    
    def is_keyword_stuffing(text: str, keyword: str) -> bool:
        """
        Detect if keyword appears in a stuffing pattern.
        Returns True if it looks like stuffing (should be rejected).
        Requires ACTION VERBS or CONTEXT PHRASES nearby to be genuine.
        """
        # Find the keyword in text
        keyword_pos = text.find(keyword)
        if keyword_pos == -1:
            return False
        
        # Get surrounding context (30 chars before, 100 chars after for action context)
        start = max(0, keyword_pos - 30)
        end = min(len(text), keyword_pos + len(keyword) + 100)
        context = text[start:end]
        
        # Check for action verbs (showing actual use)
        has_action = any(verb in context for verb in action_verbs)
        
        # Check for context phrases (showing experience claims)
        has_phrase = any(phrase in context for phrase in context_phrases)
        
        # If no action verbs AND no context phrases, it's keyword stuffing
        return not (has_action or has_phrase)
    
    def concept_is_matched(concept_name: str, keywords: list) -> bool:
        """
        Determine if a concept is genuinely matched (not just keyword stuffed).
        Requires at least one keyword to appear in meaningful context.
        """
        matched_with_context = 0
        
        for keyword in keywords:
            if keyword in resume_lower:
                # Check if this keyword appears in genuine context
                if not is_keyword_stuffing(resume_lower, keyword):
                    matched_with_context += 1
        
        # Concept is matched if at least one keyword appears in genuine context
        return matched_with_context > 0
    
    # Count how many concepts are matched with meaningful context
    matched_concepts = 0
    for concept, keywords in all_concepts.items():
        if concept_is_matched(concept, keywords):
            matched_concepts += 1
    
    # CALIBRATION: Non-linear scoring - adjusted for 12 total concepts (6 project + 6 architecture)
    # Elite profiles need 6+ concepts, good profiles need 4-5, early-career can score with 2-3
    if matched_concepts >= 6:
        score = 85.0
    elif matched_concepts >= 5:
        score = 70.0
    elif matched_concepts >= 4:
        score = 55.0
    elif matched_concepts >= 3:
        score = 40.0
    elif matched_concepts >= 2:
        score = 25.0
    elif matched_concepts == 1:
        score = 10.0
    else:
        score = 0.0
    
    return score


def calculate_ats_score(required_coverage: float, general_skill: float, title: float, impact: float) -> float:
    """
    Calculate traditional ATS score.
    Focuses on keyword matching and basic qualifications.
    CALIBRATED: More forgiving, keyword-focused.
    Weights: 60% required skills, 20% general skills, 10% title, 10% impact
    """
    # ATS is more keyword-driven, less focused on impact
    ats_score = (required_coverage * 0.6) + (general_skill * 0.2) + (title * 0.1) + (impact * 0.1)
    
    # NORMALIZATION: Apply slight boost for keyword matching (ATS-friendly)
    if required_coverage >= 80:
        ats_score = min(ats_score * 1.1, 100.0)  # 10% boost for strong keyword match
    
    return round(ats_score, 2)


def calculate_faang_score(impact: float, scale: float, technical_depth: float) -> float:
    """
    Calculate FAANG-style score.
    Focuses on impact, scale, and technical depth.
    CALIBRATED: Stricter requirements, all three dimensions matter.
    Weights: 35% impact, 35% scale, 30% technical depth
    """
    # CALIBRATION: FAANG requires excellence across all dimensions
    # Apply penalty if any dimension is too low
    min_score = min(impact, scale, technical_depth)
    
    # Base calculation
    faang_score = (impact * 0.35) + (scale * 0.35) + (technical_depth * 0.3)
    
    # PENALTY: If weakest dimension is below 30, apply penalty
    if min_score < 30:
        penalty_multiplier = 0.7  # 30% penalty
        faang_score *= penalty_multiplier
    elif min_score < 50:
        penalty_multiplier = 0.85  # 15% penalty
        faang_score *= penalty_multiplier
    
    # NORMALIZATION: FAANG is harder - cap effective max at 90
    faang_score = min(faang_score, 90.0)
    
    return round(faang_score, 2)


def interpret_resume_match(score: float) -> str:
    """
    Provide user-friendly interpretation of resume match score.
    Labels focus on ATS compatibility and automated screening likelihood.
    NO SCORING LOGIC - pure interpretation layer.
    """
    if score >= 90:
        return "Very high likelihood of passing automated screening."
    elif score >= 75:
        return "Likely to pass most ATS filters."
    elif score >= 60:
        return "Moderate ATS alignment. Optimization recommended."
    else:
        return "High risk of automated rejection."


def interpret_interview_strength(score: float) -> str:
    """
    Provide user-friendly interpretation of interview strength score.
    Labels focus on competitive engineering profile and career growth.
    NO SCORING LOGIC - pure interpretation layer.
    """
    if score >= 75:
        return "Strong competitive engineering profile."
    elif score >= 55:
        return "Solid profile but missing senior-level signals."
    elif score >= 35:
        return "Developing engineering depth."
    else:
        return "Limited competitive differentiation."


def calculate_final_score(required_coverage: float, general_skill: float, title: float, impact: float) -> float:
    """
    Calculate weighted final score.
    Weights: 50% required skills, 25% general skills, 10% title match, 15% impact
    """
    final = (required_coverage * 0.5) + (general_skill * 0.25) + (title * 0.1) + (impact * 0.15)
    return round(final, 2)


def score_resume(resume_text: str, job_description: str) -> dict:
    """
    Main scoring function that orchestrates all scoring logic.
    First validates mandatory requirements, then scores if passed.
    Returns both ATS and FAANG scores.
    
    Args:
        resume_text: The candidate's resume as text
        job_description: The job description as text
    
    Returns:
        Dictionary with status, dual scores, and breakdown
    """
    # STEP 1: Extract and validate mandatory requirements
    mandatory_requirements = extract_mandatory_requirements(job_description)
    validation_result = validate_mandatory(resume_text, mandatory_requirements)
    
    # If mandatory requirements not met, reject immediately
    if not validation_result["passed"]:
        return {
            "status": "rejected",
            "reasons": validation_result["reasons"],
            "resume_match_score": 0,
            "resume_match_interpretation": interpret_resume_match(0),
            "interview_strength_score": 0,
            "interview_strength_interpretation": interpret_interview_strength(0),
            "breakdown": {
                "impact_score": 0,
                "scale_score": 0,
                "technical_depth_score": 0
            }
        }
    
    # STEP 2: Passed mandatory checks, proceed with scoring
    # Extract required skills from job description
    required_skills = extract_required_skills(job_description)
    
    # Calculate required skill coverage
    required_coverage, matched_count, total_required = calculate_required_skill_coverage(
        resume_text, required_skills
    )
    
    # Calculate general skill match
    resume_keywords = extract_keywords(resume_text)
    job_keywords = extract_keywords(job_description)
    general_skill_score = calculate_general_skill_score(resume_keywords, job_keywords)
    
    # Calculate title match
    title_score = calculate_title_score(resume_text, job_description)
    
    # Calculate impact, scale, and technical depth
    impact_score = detect_quantified_impact(resume_text)
    scale_score = detect_scale(resume_text)
    technical_depth_score = detect_technical_depth(resume_text)
    
    # Calculate both ATS and FAANG scores
    ats_score = calculate_ats_score(required_coverage, general_skill_score, title_score, impact_score)
    faang_score = calculate_faang_score(impact_score, scale_score, technical_depth_score)
    
    # Generate interpretations
    resume_match_interpretation = interpret_resume_match(ats_score)
    interview_strength_interpretation = interpret_interview_strength(faang_score)
    
    return {
        "status": "accepted",
        "resume_match_score": ats_score,
        "resume_match_interpretation": resume_match_interpretation,
        "interview_strength_score": faang_score,
        "interview_strength_interpretation": interview_strength_interpretation,
        "breakdown": {
            "impact_score": impact_score,
            "scale_score": scale_score,
            "technical_depth_score": technical_depth_score
        }
    }
