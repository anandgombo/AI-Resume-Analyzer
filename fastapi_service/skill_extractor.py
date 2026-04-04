"""
Skill Extractor Module
Extracts skills from resume text using NLP techniques
"""

import re
from typing import List, Set
import logging

logger = logging.getLogger(__name__)

# Comprehensive skill database
SKILLS_DATABASE = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php",
    "swift", "kotlin", "go", "rust", "scala", "r", "matlab", "perl",
    
    # Web Technologies
    "html", "css", "react", "angular", "vue", "vue.js", "react.js", "node.js",
    "express", "express.js", "django", "flask", "fastapi", "spring", "asp.net",
    "jquery", "bootstrap", "tailwind", "sass", "less", "webpack",
    
    # Databases
    "sql", "mysql", "postgresql", "mongodb", "redis", "cassandra", "oracle",
    "sqlite", "mariadb", "dynamodb", "firebase", "elasticsearch",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "gitlab",
    "github", "terraform", "ansible", "chef", "puppet", "ci/cd",
    
    # Data Science & ML
    "machine learning", "deep learning", "data science", "artificial intelligence",
    "neural networks", "tensorflow", "pytorch", "keras", "scikit-learn", "pandas",
    "numpy", "matplotlib", "seaborn", "nlp", "computer vision", "opencv",
    
    # Mobile Development
    "android", "ios", "react native", "flutter", "xamarin", "ionic",
    
    # Other Technologies
    "git", "linux", "unix", "bash", "powershell", "rest api", "graphql",
    "microservices", "agile", "scrum", "jira", "apache", "nginx",
    
    # Soft Skills
    "leadership", "communication", "teamwork", "problem solving", "analytical",
    "project management", "time management", "critical thinking",
    
    # Business & Tools
    "excel", "powerpoint", "word", "tableau", "power bi", "salesforce",
    "sap", "crm", "erp",
}

# Skill variations and synonyms
SKILL_VARIATIONS = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "reactjs": "react.js",
    "nodejs": "node.js",
    "expressjs": "express.js",
    "vuejs": "vue.js",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "k8s": "kubernetes",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "cv": "computer vision",
}


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from resume text
    
    Args:
        text: Resume text
    
    Returns:
        List of extracted skills
    """
    if not text:
        logger.warning("Empty text provided for skill extraction")
        return []
    
    # Convert to lowercase for matching
    text_lower = text.lower()
    
    # Extract skills
    found_skills: Set[str] = set()
    
    # Method 1: Direct matching
    for skill in SKILLS_DATABASE:
        # Use word boundaries for accurate matching
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
    
    # Method 2: Check for skill variations
    for variation, standard_skill in SKILL_VARIATIONS.items():
        pattern = r'\b' + re.escape(variation) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(standard_skill)
    
    # Method 3: Extract version numbers (e.g., "Python 3.9")
    version_pattern = r'\b([a-z]+)\s+\d+(\.\d+)?'
    matches = re.findall(version_pattern, text_lower)
    for match in matches:
        skill_name = match[0]
        if skill_name in SKILLS_DATABASE:
            found_skills.add(skill_name)
    
    # Convert to sorted list
    skills_list = sorted(list(found_skills))
    
    logger.info(f"Extracted {len(skills_list)} skills from resume")
    return skills_list


def get_skill_categories(skills: List[str]) -> dict:
    """
    Categorize skills into different domains
    
    Args:
        skills: List of skills
    
    Returns:
        Dictionary with categorized skills
    """
    categories = {
        "Programming Languages": [],
        "Web Technologies": [],
        "Databases": [],
        "Cloud & DevOps": [],
        "Data Science & ML": [],
        "Mobile Development": [],
        "Tools & Others": []
    }
    
    programming_langs = {"python", "java", "javascript", "typescript", "c++", "c#", 
                        "ruby", "php", "swift", "kotlin", "go", "rust"}
    web_tech = {"html", "css", "react", "angular", "vue", "django", "flask", 
                "node.js", "express", "bootstrap"}
    databases = {"sql", "mysql", "postgresql", "mongodb", "redis", "oracle"}
    cloud_devops = {"aws", "azure", "docker", "kubernetes", "jenkins", "ci/cd"}
    data_ml = {"machine learning", "deep learning", "tensorflow", "pytorch", 
               "pandas", "numpy", "data science"}
    mobile = {"android", "ios", "react native", "flutter"}
    
    for skill in skills:
        if skill in programming_langs:
            categories["Programming Languages"].append(skill)
        elif skill in web_tech:
            categories["Web Technologies"].append(skill)
        elif skill in databases:
            categories["Databases"].append(skill)
        elif skill in cloud_devops:
            categories["Cloud & DevOps"].append(skill)
        elif skill in data_ml:
            categories["Data Science & ML"].append(skill)
        elif skill in mobile:
            categories["Mobile Development"].append(skill)
        else:
            categories["Tools & Others"].append(skill)
    
    # Remove empty categories
    categories = {k: v for k, v in categories.items() if v}
    
    return categories


def get_skill_recommendations(skills: List[str]) -> List[str]:
    """
    Suggest additional skills based on found skills
    
    Args:
        skills: List of found skills
    
    Returns:
        List of recommended skills
    """
    recommendations = []
    
    # If Python found, recommend related tools
    if "python" in skills:
        potential = ["django", "flask", "fastapi", "pandas", "numpy"]
        recommendations.extend([s for s in potential if s not in skills])
    
    # If JavaScript found, recommend frameworks
    if "javascript" in skills:
        potential = ["react", "angular", "vue", "node.js"]
        recommendations.extend([s for s in potential if s not in skills])
    
    # If database skill found, recommend SQL
    db_skills = {"mysql", "postgresql", "mongodb"}
    if any(db in skills for db in db_skills) and "sql" not in skills:
        recommendations.append("sql")
    
    # If web development skills, recommend git
    web_skills = {"html", "css", "javascript", "react", "angular"}
    if any(web in skills for web in web_skills) and "git" not in skills:
        recommendations.append("git")
    
    return list(set(recommendations))[:5]  # Return top 5 unique recommendations


# Test function
def test_skill_extraction():
    """
    Test skill extraction
    """
    sample_text = """
    Senior Python Developer with 5+ years of experience.
    
    Skills:
    - Python, Django, Flask, FastAPI
    - JavaScript, React.js, Node.js
    - PostgreSQL, MongoDB, Redis
    - AWS, Docker, Kubernetes
    - Machine Learning, TensorFlow, Pandas
    - Git, CI/CD, Agile
    
    Experience with RESTful APIs and microservices architecture.
    """
    
    print("Sample Resume Text:")
    print("=" * 50)
    print(sample_text)
    print("=" * 50)
    
    skills = extract_skills(sample_text)
    print(f"\nExtracted Skills ({len(skills)}):")
    for skill in skills:
        print(f"  - {skill}")
    
    print("\nSkill Categories:")
    categories = get_skill_categories(skills)
    for category, category_skills in categories.items():
        print(f"\n{category}:")
        for skill in category_skills:
            print(f"  - {skill}")
    
    print("\nRecommended Skills:")
    recommendations = get_skill_recommendations(skills)
    for rec in recommendations:
        print(f"  - {rec}")


if __name__ == "__main__":
    test_skill_extraction()