"""
Resume Scorer Module
Calculates resume score based on extracted skills and other factors
"""

from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

# Skill weights by category
SKILL_WEIGHTS = {
    # High-demand technical skills (weight: 2.0)
    "python": 2.0,
    "javascript": 2.0,
    "java": 2.0,
    "react": 2.0,
    "node.js": 2.0,
    "aws": 2.0,
    "docker": 2.0,
    "kubernetes": 2.0,
    "machine learning": 2.0,
    "data science": 2.0,
    
    # Important technical skills (weight: 1.5)
    "django": 1.5,
    "flask": 1.5,
    "fastapi": 1.5,
    "angular": 1.5,
    "vue": 1.5,
    "postgresql": 1.5,
    "mongodb": 1.5,
    "azure": 1.5,
    "tensorflow": 1.5,
    "pytorch": 1.5,
    
    # Standard technical skills (weight: 1.0)
    "html": 1.0,
    "css": 1.0,
    "sql": 1.0,
    "git": 1.0,
    "linux": 1.0,
    "rest api": 1.0,
    
    # Soft skills and tools (weight: 0.5)
    "agile": 0.5,
    "scrum": 0.5,
    "leadership": 0.5,
    "communication": 0.5,
}

# Default weight for skills not in the weight dictionary
DEFAULT_SKILL_WEIGHT = 1.0

# Maximum possible score
MAX_SCORE = 100

# Minimum skills for various score brackets
SCORE_BRACKETS = {
    "excellent": 15,    # 15+ skills
    "good": 10,         # 10-14 skills
    "average": 5,       # 5-9 skills
    "below_average": 1  # 1-4 skills
}


def calculate_score(skills: List[str]) -> int:
    """
    Calculate resume score based on extracted skills
    
    Scoring Algorithm:
    1. Weighted sum of skills
    2. Bonus for skill diversity
    3. Bonus for high number of skills
    4. Normalized to 0-100 scale
    
    Args:
        skills: List of extracted skills
    
    Returns:
        Resume score (0-100)
    """
    if not skills or len(skills) == 0:
        logger.warning("No skills provided for scoring")
        return 0
    
    # Calculate base score from weighted skills
    base_score = calculate_weighted_score(skills)
    
    # Apply quantity bonus
    quantity_bonus = calculate_quantity_bonus(len(skills))
    
    # Apply diversity bonus
    diversity_bonus = calculate_diversity_bonus(skills)
    
    # Calculate total score
    total_score = base_score + quantity_bonus + diversity_bonus
    
    # Normalize to 0-100
    final_score = min(int(total_score), MAX_SCORE)
    
    logger.info(f"Score Calculation: Base={base_score:.2f}, "
                f"Quantity Bonus={quantity_bonus:.2f}, "
                f"Diversity Bonus={diversity_bonus:.2f}, "
                f"Final={final_score}")
    
    return final_score


def calculate_weighted_score(skills: List[str]) -> float:
    """
    Calculate weighted sum of skills
    
    Args:
        skills: List of skills
    
    Returns:
        Weighted score
    """
    total_weight = 0.0
    
    for skill in skills:
        skill_lower = skill.lower()
        weight = SKILL_WEIGHTS.get(skill_lower, DEFAULT_SKILL_WEIGHT)
        total_weight += weight
    
    # Normalize: assume average of 10 skills with weight 1.5 each = 15
    # This gives a base score of ~40 for average candidate
    normalized_score = (total_weight / 15) * 40
    
    return min(normalized_score, 50)  # Cap base score at 50


def calculate_quantity_bonus(skill_count: int) -> float:
    """
    Calculate bonus based on number of skills
    
    Args:
        skill_count: Number of skills
    
    Returns:
        Quantity bonus
    """
    if skill_count >= SCORE_BRACKETS["excellent"]:
        return 20.0
    elif skill_count >= SCORE_BRACKETS["good"]:
        return 15.0
    elif skill_count >= SCORE_BRACKETS["average"]:
        return 10.0
    elif skill_count >= SCORE_BRACKETS["below_average"]:
        return 5.0
    else:
        return 0.0


def calculate_diversity_bonus(skills: List[str]) -> float:
    """
    Calculate bonus for skill diversity across categories
    
    Args:
        skills: List of skills
    
    Returns:
        Diversity bonus
    """
    categories = {
        "programming": {"python", "java", "javascript", "c++", "c#"},
        "web": {"html", "css", "react", "angular", "vue", "django", "flask"},
        "database": {"sql", "postgresql", "mongodb", "mysql", "redis"},
        "cloud": {"aws", "azure", "gcp", "docker", "kubernetes"},
        "data": {"machine learning", "data science", "tensorflow", "pandas"},
    }
    
    categories_covered = 0
    skills_lower = [s.lower() for s in skills]
    
    for category, category_skills in categories.items():
        if any(skill in skills_lower for skill in category_skills):
            categories_covered += 1
    
    # Give 2 points per category covered (max 10 points)
    diversity_bonus = categories_covered * 2.0
    
    return min(diversity_bonus, 10.0)


def get_score_analysis(skills: List[str], score: int) -> Dict:
    """
    Get detailed score analysis and recommendations
    
    Args:
        skills: List of skills
        score: Calculated score
    
    Returns:
        Dictionary with analysis details
    """
    analysis = {
        "score": score,
        "rating": get_score_rating(score),
        "skill_count": len(skills),
        "strengths": [],
        "improvements": [],
        "recommendations": []
    }
    
    # Determine strengths
    if len(skills) >= 15:
        analysis["strengths"].append("Excellent number of technical skills")
    
    high_value_skills = [s for s in skills if SKILL_WEIGHTS.get(s.lower(), 0) >= 1.5]
    if len(high_value_skills) >= 5:
        analysis["strengths"].append("Strong portfolio of in-demand skills")
    
    # Determine areas for improvement
    if len(skills) < 10:
        analysis["improvements"].append("Consider expanding your technical skill set")
    
    if score < 60:
        analysis["recommendations"].append("Focus on learning high-demand technologies")
        analysis["recommendations"].append("Consider certifications in cloud platforms (AWS, Azure)")
        analysis["recommendations"].append("Build projects showcasing multiple skills")
    
    return analysis


def get_score_rating(score: int) -> str:
    """
    Get text rating for score
    
    Args:
        score: Resume score
    
    Returns:
        Text rating
    """
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    elif score >= 40:
        return "Average"
    elif score >= 20:
        return "Below Average"
    else:
        return "Needs Improvement"


# Test function
def test_scoring():
    """
    Test scoring function with sample data
    """
    test_cases = [
        {
            "name": "Senior Full-Stack Developer",
            "skills": ["python", "django", "javascript", "react", "postgresql", 
                      "aws", "docker", "git", "rest api", "html", "css"]
        },
        {
            "name": "Junior Developer",
            "skills": ["python", "html", "css", "javascript", "git"]
        },
        {
            "name": "Data Scientist",
            "skills": ["python", "machine learning", "tensorflow", "pandas", 
                      "numpy", "sql", "aws", "docker", "jupyter"]
        },
        {
            "name": "Beginner",
            "skills": ["html", "css"]
        }
    ]
    
    print("Resume Scoring Test")
    print("=" * 70)
    
    for test in test_cases:
        skills = test["skills"]
        score = calculate_score(skills)
        analysis = get_score_analysis(skills, score)
        
        print(f"\n{test['name']}")
        print("-" * 70)
        print(f"Skills ({len(skills)}): {', '.join(skills)}")
        print(f"Score: {score}/100 ({analysis['rating']})")
        
        if analysis['strengths']:
            print(f"Strengths:")
            for strength in analysis['strengths']:
                print(f"  ✓ {strength}")
        
        if analysis['improvements']:
            print(f"Areas for Improvement:")
            for improvement in analysis['improvements']:
                print(f"  ! {improvement}")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    test_scoring()